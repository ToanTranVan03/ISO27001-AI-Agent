export const overviewLabels={Compliant:'Tuân thủ','Non-Compliant':'Không tuân thủ','Partially Compliant':'Tuân thủ một phần','Insufficient Evidence':'Chưa đủ bằng chứng','Not Applicable':'Không áp dụng',NOT_EVALUATED:'Chưa đánh giá',RUNNING:'Đang xử lý',STALE:'Cần đánh giá lại'};
export function currentOutcome(control){
 if(control.workflow_status==='RUNNING')return 'RUNNING';
 if(control.assessment_state==='stale')return 'STALE';
 if(control.human_review_current&&control.human_review?.conclusion in overviewLabels)return control.human_review.conclusion;
 return control.latest_evaluation_id&&control.conclusion in overviewLabels?control.conclusion:'NOT_EVALUATED';
}
export function summarizeControls(controls){
 const statusCounts=Object.fromEntries(Object.keys(overviewLabels).map(s=>[s,0])),groups={};
 for(const c of controls){const status=currentOutcome(c),group=c.control_id.split('.').slice(0,2).join('.');statusCounts[status]++;groups[group]??={total:0,status_counts:Object.fromEntries(Object.keys(overviewLabels).map(s=>[s,0]))};groups[group].total++;groups[group].status_counts[status]++;}
 return {total:controls.length,status_counts:statusCounts,groups,evaluated:controls.filter(c=>c.latest_evaluation_id).length,source_ready:controls.filter(c=>c.usable_source_count>0).length,human_reviewed:controls.filter(c=>c.human_review_current).length};
}
export function filterControls(controls,{query='',status='all',group='all'}={}){
 const normalize=s=>String(s).normalize('NFD').replace(/\p{M}/gu,'').replaceAll('đ','d').replaceAll('Đ','D').toLocaleLowerCase();
 return controls.filter(c=>(group==='all'||c.control_id.split('.')[1]===group)&&(status==='all'||currentOutcome(c)===status)&&normalize(c.control_id+' '+c.name).includes(normalize(query)));
}
