const form = document.querySelector('#evaluation');
form?.addEventListener('invalid', event => {
  const panel = event.target.closest('details');
  if (panel) panel.open = true;
}, true);
form?.addEventListener('submit', event => {
  if (!['Kirim penilaian', 'Kirim ulang'].includes(event.submitter?.value)) return;
  for (const panel of form.querySelectorAll('.variable')) {
    const link = panel.querySelector('input[type=url]');
    if (!link) continue;
    const choice = panel.querySelector('input:checked');
    if (!choice || (choice.closest('label').dataset.proof === '1' && !link.value.trim())) {
      event.preventDefault();
      panel.open = true;
      const target = choice ? link : panel.querySelector('input');
      target.focus();
      target.setCustomValidity(choice ? 'Tambahkan tautan bukti.' : 'Pilih tingkat.');
      target.reportValidity();
      target.setCustomValidity('');
      break;
    }
  }
});
