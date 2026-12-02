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

export function EvidenceReferences({references, current = []}) {
  return <ul className="space-y-1">
    {references.map(ref => {
      const match = current.find(source => source.evidence_id === ref.evidence_id && source.sha256_hash === ref.sha256_hash);
      return <li key={ref.evidence_id} className="break-all text-xs">
        {ref.evidence_id} · SHA-256 {ref.sha256_hash}<br/>
        {match ? `${sourceLabel(match)} · ${match.source}` : 'Nguồn hiện hành chưa khớp bản đã lưu.'}
      </li>;
    })}
  </ul>;
}
