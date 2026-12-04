(() => {
  const input = document.getElementById('guide-search');
  if (!input) return;
  const cards = [...document.querySelectorAll('[data-guide-card]')];
  input.addEventListener('input', () => {
    const query = input.value.trim().toLowerCase();
    let count = 0;
    for (const card of cards) {
      card.hidden = !card.dataset.search.toLowerCase().includes(query);
      if (!card.hidden) count++;
    }
    document.getElementById('guide-count').textContent = count ? `${count} ${count === 1 ? 'guide' : 'guides'}` : 'No matching guides. Try another topic or browse the categories.';
  });
})();
