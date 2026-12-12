export function updateMappingTable(preview,spec,scope,headerRow,columns){
 if(!preview.some(t=>t.scope===scope))throw Error('Bảng không thuộc bản xem trước.');
 const tables=preview.map(t=>spec?.tables?.find(r=>r.scope===t.scope)||{scope:t.scope,header_row:t.header_row,columns:{}});
 return {...spec,tables:tables.map(t=>t.scope===scope?{scope,header_row:headerRow,columns:{...columns}}:t)};
}
