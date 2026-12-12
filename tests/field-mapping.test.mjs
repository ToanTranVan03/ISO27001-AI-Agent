import test from 'node:test';
import assert from 'node:assert/strict';
import {updateMappingTable} from '../frontend-react/src/fieldMapping.js';
const preview=[{scope:'sheet:A',header_row:3},{scope:'sheet:B',header_row:5}];
test('manual edit can add a table omitted by a model proposal',()=>{
 const spec={tables:[{scope:'sheet:A',header_row:3,columns:{'1':'employee_id'}}]};
 const result=updateMappingTable(preview,spec,'sheet:B',5,{'2':'employee_id'});
 assert.equal(result.tables.length,2);assert.equal(result.tables[1].columns['2'],'employee_id');
});
test('editing a table does not mutate the frozen proposal',()=>{
 const spec={tables:[{scope:'sheet:A',header_row:3,columns:{'1':'employee_id'}}]};
 updateMappingTable(preview,spec,'sheet:A',4,{'2':'asset_id'});
 assert.equal(spec.tables[0].header_row,3);assert.equal(spec.tables[0].columns['1'],'employee_id');
});
test('unknown table is rejected rather than silently dropping the edit',()=>{
 assert.throws(()=>updateMappingTable(preview,null,'other',1,{}));
});
