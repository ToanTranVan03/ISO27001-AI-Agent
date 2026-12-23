import test from 'node:test';
import assert from 'node:assert/strict';
import {
  buildStructuredTrace,
  classifyExecutionMode,
  describeToolSelection,
  TOOL_LABELS,
} from '../frontend-react/src/toolSelection.js';

test('available tools and observed fields survive structured trace fallback',()=>{
  const summaries=[{evidence_id:'SOURCE-1',columns:['employee_id'],facts:{period:'2026-Q4'}}];
  const trace=buildStructuredTrace([
    'REACT DECISION '+JSON.stringify({allowed_tools:['read_inventory','read_configuration'],outcome:'selected'}),
    'REACT OBSERVE '+JSON.stringify({tool:'read_inventory',status:'new_sources',evidence_ids:['SOURCE-1'],source_summaries:summaries}),
  ]);
  assert.deepEqual(trace[0].allowed_tools,['read_inventory','read_configuration']);
  assert.deepEqual(trace[1].source_summaries,summaries);
});

test('real mixed-language Qwen explanation uses a labeled tool description, preserving raw audit',()=>{
  // b4db4dc9-fa9e-4e6f-8875-ecb6bd4427ba, LOCAL_OLLAMA, 09/12/2026.
  const event='REACT SELECT read_inventory: Cần đối chiếu nguồn tiếp следующий шаг для проверки соответствия требованиям A.6.1 будет чтение инвентаря.';
  const raw=JSON.stringify({audit_trail:[event]});
  const shown=describeToolSelection(event);
  assert.equal(shown.fallback,true);
  assert.match(shown.label,/read_inventory/);
  assert.match(shown.summary,/Mô tả phép đọc: Thu hồ sơ kiểm kê/);
  assert.match(shown.summary,/xem JSON chi tiết/);
  assert.doesNotMatch(shown.summary,/\p{Script=Cyrillic}/u);
  assert.equal(JSON.stringify({audit_trail:[event]}),raw);
  assert.match(raw,/следующий/);
});

test('Vietnamese model reason stays attributed to the Agent',()=>{
  const shown=describeToolSelection('REACT SELECT read_configuration: Cần đọc danh mục cho phép.');
  assert.equal(shown.fallback,false);
  assert.equal(shown.summary,'Lý do Agent: Cần đọc danh mục cho phép.');
});

test('Chinese selection reason gets a tool description, not a fabricated translation',()=>{
  const event='REACT SELECT live_os_configuration: Cần đối chiếu nguồn tiếp检查运行时的系统配置';
  const shown=describeToolSelection(event);
  assert.equal(shown.fallback,true);
  assert.match(shown.summary,/Mô tả phép đọc: Đọc thông tin nhận diện/);
  assert.doesNotMatch(shown.summary,/\p{Script=Han}/u);
  assert.match(event,/检查/);
  assert.equal(describeToolSelection('REACT SELECT read_inventory: Cần đọc hồ sơ đúng phạm vi.').fallback,false);
});

test('legacy, observation and malformed entries do not create selection or execution steps',()=>{
  for(const event of [undefined,{},'REPORT','REACT SELECT','REACT OBSERVE {"tool":"read_inventory","evidence_ids":["LIVE-1"]}']){
    assert.equal(describeToolSelection(event),null);
  }
});

test('A.8.8 and A.8.19 tools have descriptions without inventing scope for unknown tools',()=>{
  for(const tool of Object.keys(TOOL_LABELS)){
    const shown=describeToolSelection(`REACT SELECT ${tool}: источник`);
    assert.ok(shown.label.includes(tool));
    assert.doesNotMatch(shown.summary,/Chưa có mô tả/);
  }
  assert.match(describeToolSelection('REACT SELECT future_tool: источник').summary,/Chưa có mô tả/);
});


test('classifyExecutionMode surfaces REACT_DEGRADED_MODEL_ERROR distinctly from missing evidence',()=>{
  const degraded=classifyExecutionMode({
    audit_trail:[
      'PLAN',
      'REACT DECISION {"outcome":"provider_error","detail":"timeout"}',
      'REACT STOP: provider_error: Ollama connection refused',
      'EVALUATE NO USER EVIDENCE; NO MODEL CALL',
      'VERIFY',
      'REPORT',
    ],
  });
  assert.equal(degraded.mode,'REACT_DEGRADED_MODEL_ERROR');
  assert.equal(degraded.tone,'error');
  assert.match(degraded.warning,/không đồng nghĩa thiếu tài liệu|Ollama/);
});

test('classifyExecutionMode distinguishes REACT_TRACE and LEGACY_TRACE_UNKNOWN on old and new reports',()=>{
  const reactRun=classifyExecutionMode({
    execution_mode:'REACT_TRACE',
    execution_mode_label:'Có trace ReAct · chưa xác nhận provider của lượt',
    audit_trail:['PLAN','REACT SELECT read_inventory: Đọc kiểm kê','VERIFY','REPORT'],
  });
  assert.equal(reactRun.mode,'REACT_TRACE');
  assert.equal(reactRun.tone,'ok');
  assert.equal(reactRun.warning,'');

  const linear=classifyExecutionMode({
    audit_trail:['PLAN','COLLECT','EVALUATE','VERIFY','REPORT'],
  });
  assert.equal(linear.mode,'LEGACY_TRACE_UNKNOWN');
  assert.equal(linear.tone,'warn');
  assert.match(linear.warning,/thiếu trace/);
});

test('buildStructuredTrace emits Vietnamese Thought -> Action -> Observation -> Verify phases',()=>{
  const phases=buildStructuredTrace([
    'REACT SELECT read_inventory: Cần đọc kiểm kê gói.',
    'REACT OBSERVE {"tool":"read_inventory","status":"new_sources","evidence_ids":["EV-1"]}',
    'VERIFY',
  ]);
  assert.deepEqual(
    phases.map(p=>p.phase_label),
    ['Suy luận','Hành động','Quan sát','Xác minh'],
  );
  assert.deepEqual(phases[2].evidence_ids,['EV-1']);
});
