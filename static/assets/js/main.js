

const filterButtons = document.querySelectorAll('.filters button');
const cards = document.querySelectorAll('.cards-grid .card');

filterButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        filterButtons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const filter = btn.getAttribute('data-filter');
        cards.forEach(card => {
            if(filter === 'all') {
                card.style.display = 'block';
            } else if(card.classList.contains(`card-${filter}`)) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    });
});
