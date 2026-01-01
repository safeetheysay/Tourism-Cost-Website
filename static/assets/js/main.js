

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

const menuToggle = document.querySelector('.menu-toggle');
const navLinks = document.querySelector('.cute-nav .nav-links');

menuToggle.addEventListener('click', () => {
    navLinks.classList.toggle('active');
});

const links = document.querySelectorAll('.cute-nav .nav-links a');

links.forEach(link => {
    link.addEventListener('click', () => {
        navLinks.classList.remove('active');
    });
});


document.addEventListener("DOMContentLoaded", () => {
    const dropdown = document.querySelector(".login-dropdown");
    const toggle = dropdown.querySelector(".dropdown-toggle");

    toggle.addEventListener("click", (e) => {
        e.stopPropagation();
        dropdown.classList.toggle("active");
    });

    document.addEventListener("click", () => {
        dropdown.classList.remove("active");
    });
});

setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-8px)';
        setTimeout(() => alert.remove(), 300);
    });
}, 3500);

function previewImage(event) {
  document.getElementById('previewImg').src =
    URL.createObjectURL(event.target.files[0]);
}

function removeImage() {
  document.getElementById('previewImg').src =
    "{{ url_for('static', filename='assets/img/no-user.png') }}";
}
