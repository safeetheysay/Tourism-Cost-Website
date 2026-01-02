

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


let originalPic = document.getElementById('profile-preview') ? document.getElementById('profile-preview').src : null;
let isPictureChanged = false;
let isRemovingPic = false;

function toggleEdit(field, cancel=false){
    const displayGroup = document.getElementById(field+'-display-group');
    const editDiv = document.getElementById(field+'-edit');
    
    if(cancel){
        editDiv.style.display='none';
        displayGroup.style.display='flex';
    } else {
        editDiv.style.display='block';
        displayGroup.style.display='none';
    }
}

function previewProfilePic(event){
    const preview = document.getElementById('profile-preview');
    const file = event.target.files[0];
    
    if(file){
        const reader = new FileReader();
        reader.onload = function(e){
            preview.src = e.target.result;
        }
        reader.readAsDataURL(file);
        
        isPictureChanged = true;
        isRemovingPic = false;
        
        // Show save/cancel, hide change/remove
        document.getElementById('save-pic-btn').style.display='inline-block';
        document.getElementById('cancel-pic-btn').style.display='inline-block';
        document.getElementById('change-pic-btn').style.display='none';
        document.getElementById('remove-btn').style.display='none';
    }
}

function removeProfilePic(){
    const preview = document.getElementById('profile-preview');
    preview.src = "{{ url_for('static', filename='assets/img/no-user.png') }}";
    
    // Clear the file input
    document.getElementById('profile-pic-input').value = '';
    
    // Set flags
    isPictureChanged = true;
    isRemovingPic = true;
    
    // Show save/cancel, hide change/remove
    document.getElementById('save-pic-btn').style.display='inline-block';
    document.getElementById('cancel-pic-btn').style.display='inline-block';
    document.getElementById('change-pic-btn').style.display='none';
    document.getElementById('remove-btn').style.display='none';
}

function saveProfilePic(){
    const form = document.getElementById('profile-pic-form');
    const container = document.getElementById('remove-pic-container');
    
    // Clear any previous hidden inputs
    container.innerHTML = '';
    
    // If removing picture, add the remove_picture field
    if (isRemovingPic) {
        const hiddenInput = document.createElement('input');
        hiddenInput.type = 'hidden';
        hiddenInput.name = 'remove_picture';
        hiddenInput.value = 'true';
        container.appendChild(hiddenInput);
    }
    
    // If uploading a new picture, the file input will be submitted normally
    
    // Submit the form
    form.submit();
}

function cancelProfilePic(){
    const preview = document.getElementById('profile-preview');
    if(originalPic) preview.src = originalPic;
    
    // Clear the file input
    document.getElementById('profile-pic-input').value = '';
    
    // Restore original button states
    document.getElementById('save-pic-btn').style.display='none';
    document.getElementById('cancel-pic-btn').style.display='none';
    document.getElementById('change-pic-btn').style.display='inline-block';
    document.getElementById('remove-btn').style.display='inline-block';
    
    isPictureChanged = false;
    isRemovingPic = false;
}

function confirmDelete() {
    if(confirm('Are you sure? This action cannot be undone! All your data will be permanently deleted.')) {
        document.getElementById('delete-account-form').submit();
    }
}

// Initialize Bootstrap modal if not already working
$(document).ready(function() {
    // Force modal to be properly initialized
    $('#passwordModal').modal({show: false});
});


