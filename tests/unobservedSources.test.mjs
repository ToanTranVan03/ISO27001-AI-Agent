import test from 'node:test';
import assert from 'node:assert/strict';
import {unobservedSources} from '../frontend-react/src/unobservedSources.js';

test('bound upload with missing fields can be reopened once without inventing a citation', () => {
  const input = {evidence_id:'WEB-1'};
  const r = {criteria:[{observations:[]}], evidence_ids:['WEB-1','local'],
    source_bindings:[input,input,{evidence_id:'WEB-other'},{evidence_id:'local'}]};
  assert.deepEqual(unobservedSources(r), ['WEB-1']);
  assert.deepEqual(unobservedSources({...r,subjects:[{evidence:[input]}]}), []);
  assert.deepEqual(unobservedSources({...r,criteria:[{observations:[input]}]}), []);
  assert.deepEqual(unobservedSources({}), []);
});
