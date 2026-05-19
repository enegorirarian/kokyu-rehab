// ブログフィルター
const filterBtns = document.querySelectorAll('.filter-btn');
const blogGrid = document.getElementById('blog-grid');

if (filterBtns.length && blogGrid) {
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      const filter = btn.dataset.filter;
      const cards = blogGrid.querySelectorAll('.blog-card');

      cards.forEach(card => {
        if (filter === 'all' || card.dataset.category === filter) {
          card.style.display = '';
        } else {
          card.style.display = 'none';
        }
      });
    });
  });
}

// お問い合わせフォーム送信
function handleSubmit(e) {
  e.preventDefault();
  const btn = e.target.querySelector('button[type="submit"]');
  btn.textContent = '送信しました！ありがとうございます';
  btn.disabled = true;
  e.target.reset();
}

// アクティブなナビリンクのハイライト
document.querySelectorAll('.nav-links a').forEach(link => {
  if (link.href === location.href) {
    link.classList.add('active');
  }
});
