// Кнопка меню на телефоне: открывает и закрывает меню
var burger = document.querySelector('.burger');
var nav = document.querySelector('.nav');

burger.addEventListener('click', function () {
    nav.classList.toggle('open');
    burger.classList.toggle('open');
    burger.setAttribute('aria-expanded', nav.classList.contains('open'));
});

// Телефон при вводе сам приводится к виду 8(XXX)XXX-XX-XX
var phone = document.querySelector('input[name=phone]');

if (phone) {
    phone.addEventListener('input', function () {
        var d = phone.value.replace(/\D/g, '');
        if (d === '') {
            phone.value = '';
            return;
        }
        if (d[0] !== '8') {
            d = '8' + d;
        }
        d = d.substring(0, 11);
        var v = '8';
        if (d.length > 1) v += '(' + d.substring(1, 4);
        if (d.length > 4) v += ')' + d.substring(4, 7);
        if (d.length > 7) v += '-' + d.substring(7, 9);
        if (d.length > 9) v += '-' + d.substring(9, 11);
        phone.value = v;
    });
}
