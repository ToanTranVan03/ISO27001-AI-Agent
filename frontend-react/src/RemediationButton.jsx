import {useId} from 'react';
import {busyReason} from './remediationGuards';

// Keep the original disabled gate; explanations never grant permission.
export default function RemediationButton({disabled,reason=busyReason,children,title,...props}){
 const id=useId();
 const reasons=(Array.isArray(reason)?reason:[reason]).filter(Boolean);
 const explanation=reasons.join(' ');
 const describedBy=[props['aria-describedby'],disabled?id:null].filter(Boolean).join(' ')||undefined;
 return <><button {...props} disabled={disabled} title={disabled?explanation:title} aria-describedby={describedBy}>{children}</button>{disabled&&<span id={id} className="block text-xs text-amber-200">Chưa thể thao tác: {explanation}</span>}</>;
}
