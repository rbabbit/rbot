(() => {
  const filters = document.querySelector('.equipment-filters');
  const list = document.querySelector('#equipment-list');
  if (!filters || !list) return;
  filters.hidden = false;
  filters.addEventListener('click', event => {
    const button = event.target.closest('[data-equipment-filter]');
    if (!button) return;
    const category = button.dataset.equipmentFilter;
    for (const control of filters.querySelectorAll('button')) {
      control.setAttribute('aria-pressed', String(control === button));
    }
    for (const card of list.querySelectorAll('[data-equipment-kind]')) {
      card.hidden = category !== 'all' && card.dataset.equipmentKind !== category;
    }
  });
})();
