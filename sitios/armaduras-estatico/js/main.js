/* Armaduras Roca — menú, WhatsApp, MercadoLibre opcional y calculadora de hierro doblado. */
(function () {
  "use strict";
  var D = window.DATOS || {};
  var C = D.contacto || {};

  // Google Analytics 4 opcional (ID en datos.js)
  if (D.ga4) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date()); window.gtag("config", D.ga4);
    var sg = document.createElement("script"); sg.async = true;
    sg.src = "https://www.googletagmanager.com/gtag/js?id=" + D.ga4; document.head.appendChild(sg);
  }

  function waUrl(texto) {
    return "https://wa.me/" + (C.whatsapp || "") + (texto ? "?text=" + encodeURIComponent(texto) : "");
  }

  // Datos de contacto: si se editan en datos.js, se actualizan en todas las páginas
  document.querySelectorAll("[data-c]").forEach(function (el) {
    var v = C[el.getAttribute("data-c")]; if (v) el.textContent = v;
  });
  if (C.email) document.querySelectorAll("[data-c-mail]").forEach(function (a) { a.href = "mailto:" + C.email; });
  if (C.telefono) document.querySelectorAll("[data-c-tel]").forEach(function (a) { a.href = "tel:" + C.telefono; });

  // Menú mobile
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) btn.addEventListener("click", function () {
    var a = nav.classList.toggle("abierto");
    btn.setAttribute("aria-expanded", a ? "true" : "false");
  });

  // Links de WhatsApp: <a data-wa="mensaje">
  document.querySelectorAll("[data-wa]").forEach(function (a) {
    a.href = waUrl(a.getAttribute("data-wa"));
    a.target = "_blank"; a.rel = "noopener";
  });

  // MercadoLibre: solo se muestra si hay URL en datos.js
  document.querySelectorAll("[data-ml]").forEach(function (el) {
    if (D.mercadolibre_url) {
      el.classList.remove("oculto");
      el.href = D.mercadolibre_url; el.target = "_blank"; el.rel = "noopener";
    }
  });

  var y = document.getElementById("anio"); if (y) y.textContent = new Date().getFullYear();

  // Botón flotante de WhatsApp: se esconde mientras se ve el hero o la calculadora
  var flota = document.querySelector(".wa-flota");
  if (flota && "IntersectionObserver" in window) {
    var visibles = new Set();
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) visibles.add(e.target); else visibles.delete(e.target); });
      flota.classList.toggle("escondida", visibles.size > 0);
    });
    document.querySelectorAll(".hero, #calc").forEach(function (el) { io.observe(el); });
  }

  /* ================= CALCULADORA =================
     Medidas del estribo EXTERIORES (de afuera a afuera del hierro), en cm. d = diámetro.
     R = radio del doblez sobre el eje = (mandril/2 + 1/2)·d = 2,5·d con mandril de 4d.
     G = tramo recto de cada gancho = max(6·d; 75 mm).
     Rectangular / cuadrado (a = A − d, b = B − d, medidas sobre el eje):
       con ganchos:  L = 2a + 2b − 8R + 3·(π/2)·R + Σ(θ·R + G)    [θ en radianes: 135° = 2,356; 90° = 1,571]
                     (135°: +1,425·R respecto de 2a+2b+2G; 90°: −0,15·R)
       soldado:      L = 2a + 2b − 8R + 2π·R
     Aro:            L = π·(D − d) + Σ(θ·R + G)        (soldado: π·(D − d))
     Espiral:        vueltas = H/p (+ 2 × 1,5 de anclaje); L = vueltas · √((π(D − d))² + p²)
     Traba (A = entre caras exteriores de las barras que abraza):
                     L = A + d − 2R + Σ(θ·R + G)        (barra recta: L = A)
     Modo columna/viga: estribo = medida del elemento − 2 × recubrimiento
                     (traba: − 2 × recubrimiento − 2 × d del estribo, que se toma igual a d).
     Largo redondeado al cm para arriba. Kilos = largo (m) × cantidad × kg/m.            */
  var calc = document.getElementById("calc");
  if (!calc) return;

  var hierros = D.hierros || [], ganchos = D.ganchos || [];
  var f = calc.querySelector("form");
  var $ = function (s) { return calc.querySelector(s); };
  var selG = f.elements.gancho;
  var mandril = D.mandril_d || 4;
  var NOMBRE = { rect: "Estribo rectangular", cuad: "Estribo cuadrado", aro: "Aro", espiral: "Espiral", traba: "Traba" };

  var dBox = $(".diams");
  hierros.forEach(function (h) {
    var l = document.createElement("label");
    l.innerHTML = '<input type="radio" name="diam" value="' + h.diametro + '"' + (h.diametro === 6 ? " checked" : "") +
      '><span>Ø' + h.diametro + '</span>';
    dBox.appendChild(l);
  });
  if (f.elements.rec && !f.elements.rec.value) f.elements.rec.value = String(D.recubrimiento_cm || 2).replace(".", ",");

  function opcionesGancho(forma) {
    var prev = selG.value; selG.innerHTML = "";
    ganchos.filter(function (g) { return g.para.indexOf(forma) >= 0; }).forEach(function (g) {
      var o = document.createElement("option"); o.value = g.id; o.textContent = g.nombre; selG.appendChild(o);
    });
    if ([].some.call(selG.options, function (o) { return o.value === prev; })) selG.value = prev;
  }

  function num(name) {
    var el = f.elements[name]; if (!el) return 0;
    var v = parseFloat(String(el.value).replace(/\s/g, "").replace(",", "."));
    return isFinite(v) && v > 0 ? v : 0;
  }
  function fmt(n, dec) { return n.toLocaleString("es-AR", { minimumFractionDigits: dec, maximumFractionDigits: dec }); }
  function cm(n) { return fmt(n, n % 1 ? 1 : 0); }
  function val(name) { var el = f.elements[name]; return el ? (el.value || "") : ""; }
  function radio(name) { var el = f.querySelector("[name=" + name + "]:checked"); return el ? el.value : ""; }

  function leerForm() {
    return { forma: radio("forma"), diam: radio("diam"), modo: radio("modo"), a: val("a"), b: val("b"), rec: val("rec"),
             paso: val("paso"), alto: val("alto"), anclaje: f.elements.anclaje.checked, gancho: selG.value,
             qmodo: radio("qmodo"), cant: val("cant"), largo: val("largo"), sep: val("sep"), elem: val("elem") };
  }
  function cargarForm(p) {
    f.querySelector("[name=forma][value=" + p.forma + "]").checked = true;
    f.querySelector("[name=diam][value='" + p.diam + "']").checked = true;
    f.querySelector("[name=modo][value=" + p.modo + "]").checked = true;
    f.querySelector("[name=qmodo][value=" + p.qmodo + "]").checked = true;
    ["a", "b", "rec", "paso", "alto", "cant", "largo", "sep", "elem"].forEach(function (k) { f.elements[k].value = p[k]; });
    f.elements.anclaje.checked = p.anclaje;
    opcionesGancho(p.forma); selG.value = p.gancho;
  }

  function calcular() {
    var p = leerForm(), forma = p.forma, d = parseFloat(p.diam);
    var h = hierros.filter(function (x) { return x.diametro === d; })[0] || { kg_m: 0 };
    var g = ganchos.filter(function (x) { return x.id === p.gancho; })[0] || { angulos: [], factor: 0, minimo_mm: 0, corto: "" };
    var R = (mandril / 2 + 0.5) * d;
    var G = g.factor ? Math.max(g.factor * d, g.minimo_mm) : 0;
    var ganchosLen = g.angulos.reduce(function (s, ang) { return s + ang * Math.PI / 180 * R + G; }, 0);
    var col = p.modo === "col";
    var rec = num("rec") * 10;
    var A = num("a") * 10, B = num("b") * 10;
    if (forma === "cuad") B = A;
    var Ae = A, Be = B;                       // medidas del estribo (mm)
    if (col) {
      var resta = 2 * rec + (forma === "traba" ? 2 * d : 0);
      Ae = A - resta; Be = B - resta;
    }
    var L = 0, medidas = "", medElem = "";
    if (forma === "rect" || forma === "cuad") {
      var a = Ae - d, b = Be - d;
      if (a > 2 * R && b > 2 * R) L = g.angulos.length ? 2 * a + 2 * b - 8 * R + 1.5 * Math.PI * R + ganchosLen
                                                       : 2 * a + 2 * b - 8 * R + 2 * Math.PI * R;
      medidas = cm(Ae / 10) + " × " + cm(Be / 10) + " cm";
      if (col) medElem = (forma === "cuad" ? "columna " : "columna/viga ") + cm(A / 10) + " × " + cm(B / 10) + " cm, recubrimiento " + cm(rec / 10) + " cm";
    } else if (forma === "aro") {
      if (Ae > 2 * d) L = Math.PI * (Ae - d) + ganchosLen;
      medidas = "Ø ext. " + cm(Ae / 10) + " cm";
      if (col) medElem = "columna/pilote Ø " + cm(A / 10) + " cm, recubrimiento " + cm(rec / 10) + " cm";
    } else if (forma === "espiral") {
      var paso = num("paso") * 10, alto = num("alto") * 10;
      if (Ae > 2 * d && paso > 0 && alto > 0) {
        var vueltas = alto / paso + (p.anclaje ? 2 * (D.espiral_anclaje_vueltas || 1.5) : 0);
        L = vueltas * Math.sqrt(Math.pow(Math.PI * (Ae - d), 2) + paso * paso);
      }
      medidas = "Ø ext. " + cm(Ae / 10) + " cm, paso " + cm(paso / 10) + " cm, largo " + cm(alto / 10) + " cm" + (p.anclaje ? " (+1,5 vueltas de anclaje por punta)" : "");
      if (col) medElem = "pilote/columna Ø " + cm(A / 10) + " cm, recubrimiento " + cm(rec / 10) + " cm";
    } else {
      if (Ae > 0) L = g.angulos.length ? Ae + d - 2 * R + ganchosLen : Ae;
      medidas = cm(Ae / 10) + " cm entre caras exteriores";
      if (col) medElem = "elemento de " + cm(A / 10) + " cm, recubrimiento " + cm(rec / 10) + " cm";
    }
    var largoCm = L > 0 ? Math.ceil(L / 10) : 0;
    var cant = 0, detalleCant = "";
    if (p.qmodo === "elem" && forma !== "espiral") {
      var lg = num("largo"), sp = num("sep"), el = Math.round(num("elem"));
      if (lg > 0 && sp > 0 && el > 0) {
        var porElem = Math.floor(lg / sp) + 1; cant = porElem * el;
        detalleCant = el + (el === 1 ? " elemento" : " elementos") + " de " + cm(lg) + " cm c/" + cm(sp) + " cm = " + porElem + " por elemento";
      }
    } else cant = Math.round(num("cant"));
    var totalM = largoCm / 100 * cant;
    return { p: p, forma: forma, d: d, gancho: forma === "espiral" ? "" : g.corto, medidas: medidas, medElem: medElem,
             cant: cant, detalleCant: detalleCant, largoCm: largoCm, totalM: totalM, kg: totalM * h.kg_m,
             ok: largoCm > 0 && cant > 0, Ae: Ae, Be: Be };
  }

  function dibujar(r) {
    var s = $(".dibujo svg"), ac = "#c9d1d9", nar = "#e65312", tx = "#cfd7df", h = "";
    var t = function (x, y, txt, anc) { return '<text x="' + x + '" y="' + y + '" fill="' + tx + '" font-size="12" text-anchor="' + (anc || "middle") + '">' + txt + '</text>'; };
    var cotaA = r.Ae > 0 ? cm(r.Ae / 10) + " cm" : "A";
    if (r.forma === "rect" || r.forma === "cuad") {
      var mx = Math.max(r.Ae, r.Be) || 1, w = Math.max(60, 150 * (r.Ae / mx || .7)), hh = Math.max(50, 116 * (r.Be / mx || .7));
      var x = (260 - w) / 2 + 8, y = (170 - hh) / 2 + 6;
      h = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + hh + '" rx="8" fill="none" stroke="' + ac + '" stroke-width="6"/>';
      if (r.p.gancho === "soldado") h += '<circle cx="' + (x + w) + '" cy="' + (y + hh / 2) + '" r="5" fill="' + nar + '"/>';
      else if (r.p.gancho === "90") h += '<path d="M' + (x + w - 3) + ' ' + (y + 3) + ' v26 M' + (x + w - 3) + ' ' + (y + 3) + ' h-26" stroke="' + nar + '" stroke-width="6" stroke-linecap="round" fill="none"/>';
      else h += '<path d="M' + (x + w - 3) + ' ' + (y + 6) + ' l-24 24 M' + (x + w - 6) + ' ' + (y + 3) + ' l-24 24" stroke="' + nar + '" stroke-width="6" stroke-linecap="round"/>';
      h += '<path d="M' + x + ' ' + (y - 10) + ' h' + w + '" stroke="#6b7682" stroke-width="1" marker-start="url(#f)" marker-end="url(#f)"/>' + t(x + w / 2, y - 15, "A = " + cotaA);
      h += '<path d="M' + (x - 10) + ' ' + y + ' v' + hh + '" stroke="#6b7682" stroke-width="1"/>' + t(x - 14, y + hh / 2 + 4, "B = " + (r.Be > 0 ? cm(r.Be / 10) : "?"), "end");
    } else if (r.forma === "aro") {
      h = '<circle cx="130" cy="90" r="60" fill="none" stroke="' + ac + '" stroke-width="6"/>';
      if (r.p.gancho !== "soldado") h += '<path d="M168 44 l-22 22 M178 54 l-22 22" stroke="' + nar + '" stroke-width="6" stroke-linecap="round"/>';
      h += t(130, 94, "Ø " + cotaA);
    } else if (r.forma === "espiral") {
      var pts = ""; for (var i = 0; i <= 120; i++) { var yy = 20 + i * 1.15, xx = 130 + 62 * Math.sin(i / 120 * Math.PI * 9); pts += (i ? " L" : "M") + xx.toFixed(1) + " " + yy.toFixed(1); }
      h = '<path d="' + pts + '" stroke="' + ac + '" stroke-width="4" fill="none"/>' + t(130, 166, "Ø " + cotaA + " · paso " + (num("paso") ? cm(num("paso")) + " cm" : "?"));
    } else {
      h = '<path d="M50 110 H210" stroke="' + ac + '" stroke-width="6" stroke-linecap="round"/>' +
          '<circle cx="50" cy="96" r="8" fill="#46515e"/><circle cx="210" cy="96" r="8" fill="#46515e"/>';
      var gi = r.p.gancho;
      if (gi === "135-90" || gi === "135-135") h += '<path d="M50 110 a14 14 0 0 1 0 -28 l22 18" stroke="' + nar + '" stroke-width="6" fill="none" stroke-linecap="round"/>';
      if (gi === "135-135") h += '<path d="M210 110 a14 14 0 0 0 0 -28 l-22 18" stroke="' + nar + '" stroke-width="6" fill="none" stroke-linecap="round"/>';
      if (gi === "135-90") h += '<path d="M210 110 a14 14 0 0 0 0 -28 h-26" stroke="' + nar + '" stroke-width="6" fill="none" stroke-linecap="round"/>';
      h += t(130, 140, "A = " + cotaA + " (entre caras exteriores)");
    }
    s.innerHTML = '<defs><marker id="f" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 3h6" stroke="#6b7682"/></marker></defs>' + h;
  }

  function ui() {
    var forma = radio("forma"), modo = radio("modo"), qmodo = radio("qmodo");
    opcionesGancho(forma);
    calc.dataset.forma = forma; calc.dataset.modo = modo; calc.dataset.qmodo = forma === "espiral" ? "cant" : qmodo;
    var col = modo === "col";
    var etA = { rect: col ? "Ancho de la columna o viga (cm)" : "Lado A del estribo (cm)",
                cuad: col ? "Lado de la columna (cm)" : "Lado del estribo (cm)",
                aro: col ? "Diámetro de la columna o pilote (cm)" : "Diámetro exterior del aro (cm)",
                espiral: col ? "Diámetro del pilote o columna (cm)" : "Diámetro exterior de la espiral (cm)",
                traba: col ? "Ancho del elemento (cm)" : "Largo entre caras exteriores de las barras (cm)" };
    $(".lbl-a").textContent = etA[forma];
    $(".lbl-b").textContent = col ? "Alto de la columna o viga (cm)" : "Lado B del estribo (cm)";
    $(".lbl-cant").textContent = forma === "espiral" ? "Cantidad de espirales" : "Cantidad (unidades)";
  }

  function mostrar(r) {
    $("[data-r=largo]").textContent = r.largoCm ? cm(r.largoCm) + " cm" : "—";
    $("[data-r=metros]").textContent = r.ok ? fmt(r.totalM, 1) + " m" : "—";
    $("[data-r=kg]").textContent = r.ok ? fmt(r.kg, 1) + " kg" : "—";
    $("[data-r=estribo]").textContent = r.medElem && r.Ae > 0 ? "Medida del estribo: " + r.medidas : "";
    $("[data-r=cant]").textContent = r.detalleCant ? r.detalleCant + " → " + r.cant + " u." : "";
    var mini = document.querySelector(".calc-mini");
    if (mini) mini.textContent = (r.largoCm ? cm(r.largoCm) + " cm por pieza" : "Completá las medidas") + (r.ok ? " · " + fmt(r.kg, 1) + " kg" : "");
    dibujar(r);
  }

  function actualizar() { ui(); var r = calcular(); mostrar(r); return r; }

  function linea(r) {
    return NOMBRE[r.forma] + " " + r.medidas + (r.medElem ? " (" + r.medElem + ")" : "") +
      " · hierro del " + r.d + (r.gancho ? " · " + r.gancho : "") + " · " + r.cant + " u." +
      (r.detalleCant ? " (" + r.detalleCant + ")" : "") +
      " → corte " + cm(r.largoCm) + " cm, " + fmt(r.kg, 1) + " kg";
  }

  var pedido = [], editando = -1;

  function resumen(items) {
    var porD = {};
    items.forEach(function (r) { porD[r.d] = (porD[r.d] || 0) + r.kg; });
    return Object.keys(porD).sort(function (a, b) { return a - b; }).map(function (k) { return "Ø" + k + ": " + fmt(porD[k], 1) + " kg"; });
  }

  function textoPedido(items) {
    var kg = items.reduce(function (s, r) { return s + r.kg; }, 0);
    var t = "Hola Armaduras Roca, quiero presupuesto de hierro doblado:\n";
    items.forEach(function (r, i) { t += "\n" + (i + 1) + ") " + linea(r); });
    t += "\n\nKilos por diámetro: " + resumen(items).join(" · ");
    t += "\nTotal estimado: " + fmt(kg, 1) + " kg (calculado en la web, a confirmar).";
    var zona = (f.elements.zona.value || "").trim();
    if (zona) t += "\nEntrega / obra en: " + zona;
    return t;
  }

  function pintarPedido() {
    var box = $(".pedido"), ol = box.querySelector("ol");
    box.classList.toggle("oculto", pedido.length === 0);
    ol.innerHTML = "";
    pedido.forEach(function (r, i) {
      var li = document.createElement("li");
      var sp = document.createElement("span"); sp.textContent = linea(r); li.appendChild(sp);
      var acc = document.createElement("div"); acc.className = "item-acc";
      [["Editar", function () { cargarForm(r.p); editando = i; $("[data-accion=agregar]").textContent = "Guardar cambios"; actualizar(); f.scrollIntoView({ behavior: "smooth" }); }],
       ["Quitar", function () { pedido.splice(i, 1); if (editando === i) salirEdicion(); pintarPedido(); }]].forEach(function (a) {
        var b = document.createElement("button"); b.type = "button"; b.textContent = a[0]; b.addEventListener("click", a[1]); acc.appendChild(b);
      });
      li.appendChild(acc); ol.appendChild(li);
    });
    var kg = pedido.reduce(function (s, r) { return s + r.kg; }, 0);
    box.querySelector(".total").innerHTML = "";
    var r1 = document.createElement("span"); r1.textContent = resumen(pedido).join(" · ");
    var r2 = document.createElement("strong"); r2.textContent = "Total estimado: " + fmt(kg, 1) + " kg";
    box.querySelector(".total").append(r1, document.createElement("br"), r2);
  }
  function salirEdicion() { editando = -1; $("[data-accion=agregar]").textContent = "+ Agregar al pedido"; }

  f.addEventListener("input", actualizar);
  f.addEventListener("change", actualizar);
  f.addEventListener("submit", function (e) { e.preventDefault(); });

  function itemsParaEnviar() {
    var items = pedido.slice();
    if (!items.length) { var r = actualizar(); if (!r.ok) { aviso("Completá medidas y cantidad."); return null; } items.push(r); }
    return items;
  }
  function aviso(t) { var a = $(".calc-aviso"); a.textContent = t; clearTimeout(aviso.t); aviso.t = setTimeout(function () { a.textContent = ""; }, 4000); }

  $("[data-accion=agregar]").addEventListener("click", function () {
    var r = actualizar();
    if (!r.ok) { aviso("Completá medidas y cantidad."); return; }
    if (editando >= 0) { pedido[editando] = r; salirEdicion(); } else pedido.push(r);
    pintarPedido(); aviso("Listo, quedó en el pedido.");
  });
  $("[data-accion=enviar]").addEventListener("click", function () {
    var items = itemsParaEnviar(); if (items) window.open(waUrl(textoPedido(items)), "_blank", "noopener");
  });
  $("[data-accion=copiar]").addEventListener("click", function () {
    var items = itemsParaEnviar(); if (!items) return;
    var t = textoPedido(items);
    var ok = function () { aviso("Pedido copiado. Pegalo en un mail o mensaje."); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(ok, fallback); else fallback();
    function fallback() { var ta = document.createElement("textarea"); ta.value = t; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); ok(); } catch (e) { aviso("No se pudo copiar."); } ta.remove(); }
  });

  // Mini barra con el resultado (mobile) mientras se completan los campos
  var mini = document.querySelector(".calc-mini");
  if (mini && "IntersectionObserver" in window) {
    var formVis = false, resVis = false;
    var upd = function () { mini.classList.toggle("ver", formVis && !resVis); };
    new IntersectionObserver(function (es) { formVis = es[0].isIntersecting; upd(); }).observe(f);
    new IntersectionObserver(function (es) { resVis = es[0].isIntersecting; upd(); }, { threshold: .4 }).observe($(".cifras"));
  }

  actualizar();
  window.__calc = { calcular: calcular, textoPedido: textoPedido, actualizar: actualizar }; // para pruebas
})();
