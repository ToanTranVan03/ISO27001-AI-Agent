"""Optional local-model advice for explicitly isolated synthetic training runs."""
import hashlib
import os
import time
from uuid import uuid4
from compliance_ai.provider import local_json
from compliance_ai.semantic import PROMPT,SemanticResult
from compliance_ai.semantic_review import AUDIT_PROMPT,CRITERION_TEXT,MeaningAudit,inspect_claims,VERSION

def review_proposal(model,answer,question,result):
    """A second local-model read is advice, not independent expert verification."""
    audit=None;record={'version':VERSION,'event':'meaning_not_requested'}
    if result.evidence and all(item.quote in answer for item in result.evidence):
        record.update(run_id=str(uuid4()),model=model)
        try:
            audit,trace=local_json(model,AUDIT_PROMPT,{
                'question':question,'answer':answer,'criteria':CRITERION_TEXT,
                'claims':[item.model_dump() for item in result.evidence],
            },MeaningAudit)
            record.update(event='ollama_meaning_audit_returned',raw=audit.model_dump(),trace=trace)
        except (OSError,ValueError,KeyError,TypeError,TimeoutError):
            record['event']='meaning_audit_unavailable_or_invalid'
    return {**inspect_claims(answer,result,audit),'meaning_audit':record}

def annotate(feedback,answer,question=""):
    model=os.getenv('ISO_TRAINING_SEMANTIC_MODEL','')
    if not model or os.getenv('ISO_ISOLATED_TEST')!='1':return
    run_id=str(uuid4());start=time.monotonic()
    row={'run_id':run_id,'model':model,'answer_sha256':hashlib.sha256(answer.encode()).hexdigest(),'status':'HUMAN_REVIEW','human_review_required':True}
    try:
        result,trace=local_json(model,PROMPT,{'question':question,'answer':answer},SemanticResult)
        row.update(provider='LOCAL_OLLAMA',event='ollama_chat_returned',raw=result.model_dump(),trace=trace)
        valid=all(item.quote in answer for item in result.evidence)
        row['citations_valid']=valid
        row.update(review_proposal(model,answer,question,result))
    except (OSError,ValueError,KeyError,TypeError,TimeoutError):
        row.update(event='model_unavailable_or_invalid',status='HUMAN_REVIEW')
    row['elapsed_seconds']=time.monotonic()-start
    feedback['model_assessment']=row
