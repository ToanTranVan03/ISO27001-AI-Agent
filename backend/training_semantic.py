"""Optional local-model advice for explicitly isolated synthetic training runs."""
import hashlib
import os
import time
from uuid import uuid4
from compliance_ai.provider import local_json
from compliance_ai.semantic import PROMPT,SemanticResult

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
        row['status']='ADVISORY' if valid and not result.review else 'HUMAN_REVIEW'
    except (OSError,ValueError,KeyError,TypeError,TimeoutError):
        row.update(event='model_unavailable_or_invalid',status='HUMAN_REVIEW')
    row['elapsed_seconds']=time.monotonic()-start
    feedback['model_assessment']=row
