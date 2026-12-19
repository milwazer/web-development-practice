// Кнопка меню на телефоне: открывает и закрывает меню
var burger = document.querySelector('.burger');
var nav = document.querySelector('.nav');

burger.addEventListener('click', function () {
    nav.classList.toggle('open');
    burger.classList.toggle('open');
    burger.setAttribute('aria-expanded', nav.classList.contains('open'));
});
