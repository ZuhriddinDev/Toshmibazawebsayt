function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const btn = document.getElementById('darkModeBtn');
    
    if (document.body.classList.contains('dark-mode')) {
        localStorage.setItem('theme', 'dark');
        if(btn) btn.innerText = '☀️';
    } else {
        localStorage.setItem('theme', 'light');
        if(btn) btn.innerText = '🌙';
    }
}

// Sahifa yuklanganda tekshirish
document.addEventListener('DOMContentLoaded', function() {
    const btn = document.getElementById('darkModeBtn');
    if (localStorage.getItem('theme') === 'dark') {
        document.body.classList.add('dark-mode');
        if(btn) btn.innerText = '☀️';
    }
});