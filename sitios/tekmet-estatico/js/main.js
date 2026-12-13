/* Tek-Met — menú, WhatsApp y datos de contacto. Sin dependencias. */
(function () {
  "use strict";
  var D = window.DATOS || {}, C = D.contacto || {};

  if (D.ga4) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date()); window.gtag("config", D.ga4);
    var sg = document.createElement("script"); sg.async = true;
    sg.src = "https://www.googletagmanager.com/gtag/js?id=" + D.ga4; document.head.appendChild(sg);
  }

  function waUrl(t) { return "https://wa.me/" + (C.whatsapp || "") + (t ? "?text=" + encodeURIComponent(t) : ""); }

  document.querySelectorAll("[data-c]").forEach(function (el) {
    var v = C[el.getAttribute("data-c")]; if (v) el.textContent = v;
  });
  if (C.email) document.querySelectorAll("[data-c-mail]").forEach(function (a) { a.href = "mailto:" + C.email; });
  if (C.telefono) document.querySelectorAll("[data-c-tel]").forEach(function (a) { a.href = "tel:" + C.telefono; });
  document.querySelectorAll("[data-wa]").forEach(function (a) {
    a.href = waUrl(a.getAttribute("data-wa")); a.target = "_blank"; a.rel = "noopener";
  });

  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) btn.addEventListener("click", function () {
    var a = nav.classList.toggle("abierto");
    btn.setAttribute("aria-expanded", a ? "true" : "false");
    btn.setAttribute("aria-label", a ? "Cerrar menú" : "Abrir menú");
  });

  var y = document.getElementById("anio"); if (y) y.textContent = new Date().getFullYear();

  // Botón flotante de WhatsApp: se esconde mientras se ve el hero o el bloque de contacto
  var flota = document.querySelector(".wa-flota");
  if (flota && "IntersectionObserver" in window) {
    var vis = new Set();
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) vis.add(e.target); else vis.delete(e.target); });
      flota.classList.toggle("escondida", vis.size > 0);
    });
    document.querySelectorAll(".hero, #contacto").forEach(function (el) { io.observe(el); });
  }
})();
