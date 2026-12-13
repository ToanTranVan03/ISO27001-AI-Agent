import RemediationButton from './RemediationButton';
import {busyReason,noteReason} from './remediationGuards';
const executionOutcomes = {SUCCEEDED: 'Thao tác hoàn tất', FAILED: 'Thao tác thất bại'};
const observations = {
  AWAITING_APPROVAL: 'Chờ duyệt, chưa đo lại',
  EXECUTION_FAILED: 'Thao tác lỗi, chưa thể xác nhận đã khắc phục',
  VERIFICATION_UNAVAILABLE: 'Chưa thu được phép đo sau',
  VERIFIED_MET: 'Phép đo sau đáp ứng tiêu chí thử',
  VERIFIED_NOT_MET: 'Phép đo sau chưa đáp ứng tiêu chí thử',
};

export function LabResult({receipt}) {
  return <dl className="grid gap-2 text-xs sm:grid-cols-2">
    <div><dt className="font-semibold">Kết quả công cụ</dt><dd>{executionOutcomes[receipt.execution?.status] || receipt.execution?.status || 'Chưa chạy'}</dd></div>
    <div><dt className="font-semibold">Đo độc lập sau thao tác</dt><dd>{observations[receipt.status] || receipt.status}</dd></div>
  </dl>;
}

function sourceLabel(source) {
  if (['SERVER_MFA_LAB', 'SERVER_SOFTWARE_LAB'].includes(source.evidence_origin)) return 'Công cụ đo trong lab thử nghiệm';
  if (source.a8_capture) return 'Bản thu A.8 đã nhập';
  if (source.is_synthetic === true) return 'Nguồn mô phỏng';
  if (source.source?.startsWith('upload-source://')) return 'Hồ sơ nộp hoặc nhập vào đợt';
  return 'Nguồn trong hồ sơ đánh giá';
}

export function EvidenceReferences({references, current = [], onDownload}) {
  return <ul className="space-y-1">
    {references.map(ref => {
      const match = current.find(source => source.evidence_id === ref.evidence_id && source.sha256_hash === ref.sha256_hash);
      return <li key={ref.evidence_id} className="break-all text-xs">
        {ref.evidence_id} · SHA-256 {ref.sha256_hash}<br/>
        {match ? `${sourceLabel(match)} · ${match.source}` : 'Nguồn hiện hành chưa khớp bản đã lưu.'}
        {onDownload && match?.source?.startsWith('upload-source://') &&
          <RemediationButton type="button" className="ml-2 text-teal-200 underline" onClick={() => onDownload(match)}>
            Tải bản gốc {match.source.split('/').at(-1)}
          </RemediationButton>}
      </li>;
    })}
  </ul>;
}
import {useState} from 'react';


export function ReferenceFiles({files, canAdd, busy, onAdd, onDownload}) {
  const [file, setFile] = useState(null);
  const [note, setNote] = useState('');
  if (!files.length && !canAdd) return null;
  async function submit(event) {
    event.preventDefault();
    if (!file || note.trim().length < 10) return;
    const form = new FormData();
    form.append('file', file);
    form.append('note', note.trim());
    if (await onAdd(form)) {
      event.target.reset();
      setFile(null);
      setNote('');
    }
  }
  return <details open={files.length > 0 || undefined} className="space-y-3 rounded border border-slate-700 p-3 text-sm">
    <summary className="font-semibold">Tài liệu tham chiếu · {files.length}</summary>
    <p className="text-xs text-slate-400">Dùng để đối chiếu bên cạnh bộ bằng chứng đã gửi xác minh.</p>
    <ul className="space-y-2">{files.map(ref => <li key={ref.sha256}>
      <RemediationButton type="button" disabled={busy} reason={[busy&&busyReason].filter(Boolean)} className="break-all text-teal-200 underline"
        onClick={() => onDownload(ref)}>Tải {ref.filename}</RemediationButton>
      <p className="whitespace-pre-wrap">{ref.note}</p>
      <small className="break-all text-slate-400">SHA-256 {ref.sha256}</small>
    </li>)}</ul>
    {canAdd && <form onSubmit={submit} className="grid gap-2">
      <label>Tệp tham chiếu JSON <input type="file" accept=".json" required disabled={busy}
        onChange={event => setFile(event.target.files?.[0] || null)}/></label>
      <label>Mô tả tài liệu tham chiếu<textarea value={note} onChange={event => setNote(event.target.value)}
        required minLength={10} maxLength={2000} className="block w-full rounded border border-slate-600 bg-slate-950 p-2"/></label>
      <RemediationButton className="justify-self-start rounded border border-slate-600 px-3 py-2 disabled:opacity-40"
        disabled={busy || !file || note.trim().length < 10} reason={[busy&&busyReason,note.trim().length<10&&noteReason,!file&&'Chọn tệp tham chiếu JSON trước khi lưu.'].filter(Boolean)}>Lưu tài liệu tham chiếu</RemediationButton>
    </form>}
  </details>;
}
