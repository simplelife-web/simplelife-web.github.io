/*
  Barra de navegación de Simplelife (la misma en todas las páginas).
  Para agregar una herramienta nueva, súmala a la lista HERRAMIENTAS.
  Cada página la carga con <script src="nav.js"></script> (o "../nav.js")
  justo después de <body>; la barra aparece en ese mismo lugar.
  Aquí está también el aspecto común del sitio (función tema, al final) y el color
  de cada sección (COLORES).
*/
(function () {
  // Cada sección tiene su color: [claro, claro 2, oscuro, oscuro 2].
  // Los colores claros dan buen contraste con texto blanco; los oscuros, con texto oscuro.
  var COLORES = {
    inicio:       ['#0f7a5a', '#0c7489', '#4fd1a5', '#52c7dd'],
    transcriptor: ['#0f7a5a', '#0c7489', '#4fd1a5', '#52c7dd'],
    youtube:      ['#c4323c', '#b03a78', '#ff9097', '#f48fbd'],
    tramites:     ['#a85200', '#c4402b', '#f4a861', '#ff9a86'],
    quehagohoy:   ['#c02b6a', '#8b3fb8', '#f791bd', '#cda0f2'],
    inflacion:    ['#0b7285', '#1c64c8', '#55c9df', '#85b4ff'],
    sueldo:       ['#1c64c8', '#5b50c8', '#85b4ff', '#aba4ff'],
    prestamos:    ['#6b46c1', '#a23a9c', '#b9a0fb', '#ee9be6'],
    precios:      ['#b52f55', '#b0530f', '#f894ac', '#f4a861'],
    guias:        ['#8f5d00', '#a8480f', '#eabd58', '#f7a66f'],
    noticias:     ['#4453c4', '#0b7285', '#a0abff', '#55c9df'],
    glosario:     ['#7c3aad', '#4453c4', '#d09ef2', '#a0abff']
  };
  var HERRAMIENTAS = [
    { href: 'transcriptor/', texto: 'Transcriptor' },
    { href: 'tramites/', texto: 'Trámites' },
    { href: 'quehagohoy/', texto: '¿Qué hago hoy?' },
    // 'youtube/' oculta mientras AdSense revisa el sitio (la página sigue funcionando con su enlace).
    { href: 'inflacion/', texto: 'Inflación' },
    { href: 'sueldo/', texto: 'Sueldo' },
    { href: 'prestamos/', texto: 'Préstamos' },
    { href: 'precios/', texto: 'Precios' },
    { href: 'guias/', texto: 'Guías' },
    { href: 'noticias/', texto: 'Noticias' },
    { href: 'glosario/', texto: 'Glosario' }
  ];
  var EXTRA = [
    { href: 'acerca.html', texto: 'Acerca de' },
    { href: 'contacto.html', texto: 'Contacto' },
    { href: 'privacidad.html', texto: 'Privacidad' }
  ];

  var yo = document.currentScript;
  if (!yo) return;
  var base = new URL('./', yo.src);
  var ruta = location.pathname;
  var enInicio = ruta === base.pathname || ruta === base.pathname + 'index.html';
  var seccion = ruta.slice(base.pathname.length).split('/')[0];
  var color = COLORES[seccion] || COLORES.inicio;

  var css = '' +
    '.sl-nav{--sl-bg:#ffffff;--sl-text:#1d1d1b;--sl-muted:#5e5c56;--sl-line:#dedbd2;--sl-accent:#1f6f5c;--sl-soft:#e7f1ed;' +
    'background:var(--sl-bg);border-bottom:1px solid var(--sl-line);font:15px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--sl-text);}' +
    '@media (prefers-color-scheme:dark){.sl-nav{--sl-bg:#1e1f1d;--sl-text:#ecebe6;--sl-muted:#a3a19a;--sl-line:#34352f;--sl-accent:#4fb596;--sl-soft:#1f2d28;}}' +
    '.sl-nav *{box-sizing:border-box;}' +
    '.sl-in{max-width:1100px;margin:0 auto;padding:8px 16px;display:flex;align-items:center;gap:6px 14px;}' +
    '.sl-logo{display:inline-flex;align-items:center;gap:7px;text-decoration:none;color:var(--sl-text);font-weight:700;font-size:17px;}' +
    '.sl-logo img{width:28px;height:28px;}' +
    '.sl-logo b{color:var(--sl-accent);}' +
    '.sl-home{margin-left:auto;display:inline-flex;align-items:center;gap:6px;padding:7px 12px;border-radius:99px;background:var(--sl-accent);color:#fff;text-decoration:none;font-weight:600;font-size:14px;white-space:nowrap;}' +
    '@media (prefers-color-scheme:dark){.sl-home{color:#0d1a15;}}' +
    '.sl-home svg{width:16px;height:16px;}' +
    '.sl-links{flex:1 1 auto;min-width:0;display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;margin:0;padding:0;list-style:none;}' +
    '.sl-links::-webkit-scrollbar{display:none;}' +
    '.sl-links a{display:block;padding:6px 10px;border-radius:99px;color:var(--sl-muted);text-decoration:none;white-space:nowrap;font-size:14px;}' +
    '.sl-links a:hover,.sl-links a:focus-visible{background:var(--sl-soft);color:var(--sl-text);}' +
    '.sl-links a[aria-current]{background:var(--sl-soft);color:var(--sl-accent);font-weight:600;}' +
    '.sl-sep{width:1px;background:var(--sl-line);margin:4px 2px;}' +
    '.sl-logo,.sl-home{flex:0 0 auto;}' +
    // En pantallas táctiles, enlaces más altos para tocarlos fácil con el dedo
    '@media (pointer:coarse){.sl-links a{padding:10px 12px;}.sl-logo{min-height:40px;}}' +
    '@media (max-width:860px){.sl-in{flex-wrap:wrap;}.sl-links{order:3;flex-basis:100%;margin:0 -16px;padding:0 12px 2px;width:calc(100% + 32px);flex-basis:calc(100% + 32px);-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent);}}' +
    // En computadoras medianas todo debe caber en una fila: botón de inicio solo con la casita y enlaces más juntos
    '@media (min-width:861px){.sl-home span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);}.sl-home{padding:8px 10px;}.sl-links a{padding:6px 8px;}.sl-in{gap:6px 10px;}}' +
    // En computadora, Acerca de, Contacto y Privacidad quedan solo en el pie de página (no caben en la fila)
    '@media (min-width:861px){.sl-x{display:none;}}';

  // Enlaces del menú con su color: rayita debajo y, en la sección actual, pastilla rellena
  css += '.sl-nav{position:relative;--sl-accent:' + color[0] + ';--sl-b:' + color[1] + ';' +
    'font-family:Nunito,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:rgba(255,255,255,.88);border-bottom:0;box-shadow:0 2px 18px rgba(40,40,70,.07);}' +
    '.sl-nav::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:linear-gradient(90deg,#0f9d70,#1ba7c4,#4f6ee0,#9156cc,#d8467f,#ee7b30,#e8b020);}' +
    '.sl-links a{position:relative;font-weight:600;}' +
    '.sl-links a::after{content:"";position:absolute;left:12px;right:12px;bottom:1px;height:3px;border-radius:3px;background:var(--c,#8a8a8a);opacity:.55;}' +
    '.sl-links a:hover::after,.sl-links a:focus-visible::after{opacity:1;}' +
    '.sl-links a[aria-current]{background:var(--sl-accent);color:#fff;}' +
    '.sl-links a[aria-current]::after{display:none;}' +
    '.sl-home{background:linear-gradient(135deg,var(--sl-accent),var(--sl-b));}' +
    '@media (prefers-color-scheme:dark){.sl-nav{--sl-accent:' + color[2] + ';--sl-b:' + color[3] + ';background:rgba(30,31,36,.9);}' +
    '.sl-links a[aria-current]{color:#111218;}}';

  var st = document.createElement('style');
  st.textContent = css;
  document.head.appendChild(st);

  function enlace(item) {
    var url = new URL(item.href, base);
    var a = document.createElement('a');
    a.href = url.href;
    a.textContent = item.texto;
    var c = COLORES[item.href.replace('/', '')];
    if (c) a.style.setProperty('--c', c[0]);
    if (ruta.indexOf(url.pathname) === 0) a.setAttribute('aria-current', 'page');
    var li = document.createElement('li');
    li.appendChild(a);
    return li;
  }

  var nav = document.createElement('nav');
  nav.className = 'sl-nav';
  nav.setAttribute('aria-label', 'Simplelife');
  var dentro = document.createElement('div');
  dentro.className = 'sl-in';

  var logo = document.createElement('a');
  logo.className = 'sl-logo';
  logo.href = base.href;
  logo.title = 'Ir al inicio de Simplelife';
  logo.innerHTML = '<img src="' + new URL('logo.svg', base).href + '" alt="" width="28" height="28"><span>Simple<b>life</b></span>';
  dentro.appendChild(logo);

  var lista = document.createElement('ul');
  lista.className = 'sl-links';
  HERRAMIENTAS.forEach(function (h) { lista.appendChild(enlace(h)); });
  var sep = document.createElement('li');
  sep.className = 'sl-sep sl-x';
  sep.setAttribute('aria-hidden', 'true');
  lista.appendChild(sep);
  EXTRA.forEach(function (h) { var li = enlace(h); li.className = 'sl-x'; lista.appendChild(li); });
  dentro.appendChild(lista);

  if (!enInicio) {
    var casa = document.createElement('a');
    casa.className = 'sl-home';
    casa.href = base.href;
    casa.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg><span>Volver al inicio</span>';
    casa.title = 'Volver al inicio de Simplelife';
    dentro.appendChild(casa);
  }

  nav.appendChild(dentro);
  yo.parentNode.insertBefore(nav, yo.nextSibling);

  tema();

  // Botón «¿Te ayudo?» en todas las páginas (ver ayudante.js)
  var ayudante = document.createElement('script');
  ayudante.src = new URL('ayudante.js', base).href;
  document.head.appendChild(ayudante);
  /*
    Aspecto común de todo el sitio: letra redondeada, fondo con color, tarjetas suaves y
    botones de colores. Se añade aquí para que valga en todas las páginas sin tocarlas
    una por una; va después del estilo de cada página, así que manda sobre él.
  */
  function tema() {
    var fuente = new URL('fuentes/nunito.woff2', base).href;
    var claro = '--bg:#f7f7fc;--card:#ffffff;--line:#e6e4f0;--accent:' + color[0] + ';--accent-b:' + color[1] + ';--accent-text:#ffffff;';
    var oscuro = '--bg:#14151b;--card:#1d1f27;--line:#32343f;--accent:' + color[2] + ';--accent-b:' + color[3] + ';--accent-text:#111218;';
    var t = [
      '@font-face{font-family:Nunito;font-style:normal;font-weight:200 1000;font-display:swap;src:url("' + fuente + '") format("woff2");}',
      // Seis tonos para alternar en los cuadros
      ':root{' + claro + '--tono1:#0f9d70;--tono2:#3b82e0;--tono3:#9156cc;--tono4:#d8467f;--tono5:#e8762c;--tono6:#c79200;--mezcla:13%;}',
      '@media (prefers-color-scheme:dark){:root{' + oscuro + '--mezcla:18%;}}',
      ':root{--soft:color-mix(in srgb,var(--accent) 11%,var(--card));--brillo:color-mix(in srgb,var(--accent) 16%,transparent);}',
      'html{background:var(--bg);}',
      'body{background:transparent;position:relative;min-height:100vh;font-family:Nunito,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;}',
      'button,input,select,textarea{font-family:inherit;}',

      // Fondo: franja de color arriba y manchas suaves a los lados para que no se vea vacío
      'body::before{content:"";position:absolute;left:0;right:0;top:0;height:560px;z-index:-1;pointer-events:none;' +
        'background:radial-gradient(420px 300px at 8% 12%,color-mix(in srgb,var(--accent) 24%,transparent),transparent 70%),' +
        'radial-gradient(460px 320px at 94% 6%,color-mix(in srgb,var(--accent-b) 24%,transparent),transparent 70%),' +
        'linear-gradient(180deg,color-mix(in srgb,var(--accent) 9%,transparent),transparent);}',
      'body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;' +
        'background:radial-gradient(380px 380px at -4% 78%,color-mix(in srgb,var(--tono5) 13%,transparent),transparent 70%),' +
        'radial-gradient(420px 420px at 104% 62%,color-mix(in srgb,var(--tono3) 13%,transparent),transparent 70%),' +
        'radial-gradient(360px 300px at 60% 108%,color-mix(in srgb,var(--tono2) 12%,transparent),transparent 70%);}',

      // Títulos con una rayita de color
      'h1{letter-spacing:-.015em;font-weight:850;color:color-mix(in srgb,var(--accent) 30%,var(--text));}',
      'h1::after{content:"";display:block;width:76px;height:6px;margin-top:10px;border-radius:99px;background:linear-gradient(90deg,var(--accent),var(--accent-b));}',
      'h2{letter-spacing:-.01em;}',

      // Tarjetas redondeadas con sombra de color
      '.card,.tarjeta,.about,.perks,.fuentes,.vacio,.cifras,.mapa-caja,.tabla-cont{border-radius:24px;}',
      '.card,.tarjeta,.about,.fuentes,.vacio,.kpi,.stat,.lista li,.tram,.tema,.dato,.opcion,.pasar a{' +
        'border-color:color-mix(in srgb,var(--accent) 18%,var(--line));box-shadow:0 10px 28px -16px color-mix(in srgb,var(--accent) 45%,transparent);}',
      '.opcion,.stat,.kpi,.dato,.tram,.tema,.lista li,.ecuacion,.desglose,.motor,.aviso,.ojo,.pago,.al-dia,.pasar a,.cifras li{border-radius:18px;}',
      'main>.card:first-of-type{border-top:5px solid var(--accent);}',
      '.res,.cifras{background:linear-gradient(135deg,color-mix(in srgb,var(--accent) 15%,var(--card)),color-mix(in srgb,var(--accent-b) 9%,var(--card)));' +
        'border:1px solid color-mix(in srgb,var(--accent) 24%,transparent);border-radius:24px;}',
      '.al-dia{background:var(--soft);border-color:color-mix(in srgb,var(--accent) 24%,transparent);}',

      // Cuadros en rejilla: cada uno con un tono distinto
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n+1){--tono:var(--tono1);}',
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n+2){--tono:var(--tono2);}',
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n+3){--tono:var(--tono3);}',
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n+4){--tono:var(--tono4);}',
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n+5){--tono:var(--tono5);}',
      ':is(.lista li,.tram,.tema,.kpi,.stat,.cifras li,.pasar a):nth-child(6n){--tono:var(--tono6);}',
      // Las listas de guías envuelven cada cuadro en un <li>: ahí el tono lo pone el <li>
      '.lista>li:not(:has(>.tram)),.tram,.tema,.kpi,.stat,.cifras li,.pasar a{' +
        'background:linear-gradient(165deg,color-mix(in srgb,var(--tono,var(--accent)) var(--mezcla),var(--card)),var(--card) 80%);' +
        'border-color:color-mix(in srgb,var(--tono,var(--accent)) 30%,var(--line));}',
      '.lista>li:has(>.tram){background:none;border:0;box-shadow:none;padding:0;list-style:none;}',
      '.lista>li:has(>.tram)>.tram{height:100%;}',
      '.lista>li>.tram{--tono:inherit;flex-direction:column;align-items:flex-start;}',
      'ul.lista{padding-left:0;list-style:none;}',
      '.tema .ic,.tram .ic{display:grid;place-items:center;flex:0 0 auto;width:2.3em;height:2.3em;border-radius:16px;' +
        'background:color-mix(in srgb,var(--tono,var(--accent)) 18%,var(--card));}',
      '.tram,.tema,.pasar a,.lista li,.opcion{transition:transform .15s,box-shadow .15s,border-color .15s;}',
      'a.tram:hover,a.tema:hover,.pasar a:hover{transform:translateY(-3px);border-color:var(--tono,var(--accent));}',

      // Botones, pestañas y campos
      '.btn,.boton,button,.chip,.tab,.go,a.primary-link,.chips a,.temas a,.filtros button{border-radius:99px;}',
      '.tabs button,.tabs .tab{border-radius:20px;}',
      '.btn:not(.sec),.boton,button.primary,a.primary-link,.ambitos button[aria-pressed="true"],.seg button[aria-pressed="true"],' +
        '.tab[aria-selected="true"]:not(.tabs *),.chip[aria-pressed="true"],.filtros button[aria-pressed="true"],.temas a[aria-current="page"],.marcador{' +
        'background-color:var(--accent);background-image:linear-gradient(135deg,var(--accent),var(--accent-b));color:var(--accent-text);border-color:transparent;}',
      '.btn:not(.sec),.boton,button.primary,a.primary-link{box-shadow:0 8px 18px -8px color-mix(in srgb,var(--accent) 70%,transparent);}',
      '.ambitos,.seg{border-radius:99px;}',
      '.bar>div,.as-barra>div{background:linear-gradient(90deg,var(--accent),var(--accent-b));}',
      'input:not([type=checkbox]):not([type=radio]):not([type=range]),select,textarea{border-radius:14px;}',
      'input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--brillo);border-color:var(--accent);}',
      '.drop{border-radius:20px;background:var(--soft);border-color:color-mix(in srgb,var(--accent) 55%,transparent);}',
      '.letra button{border-radius:16px;}',
      '.miga,.ruta{font-weight:600;}',

      // Pie de página separado con una línea de colores
      'footer{position:relative;padding-top:22px;padding-bottom:28px;}',
      'footer::before{content:"";position:absolute;left:16px;top:0;width:120px;height:4px;border-radius:99px;background:linear-gradient(90deg,#0f9d70,#4f6ee0,#d8467f,#e8b020);}',

      '@media (prefers-reduced-motion:reduce){.tram,.tema,.pasar a,.lista li,.opcion{transition:none;}a.tram:hover,a.tema:hover,.pasar a:hover{transform:none;}}',
      '@media print{body::before,body::after{display:none;}}'
    ].join('\n');
    var estilo = document.createElement('style');
    estilo.id = 'sl-tema';
    estilo.textContent = t;
    document.head.appendChild(estilo);

    var barra = document.createElement('meta');
    barra.name = 'theme-color';
    barra.content = color[0];
    document.head.appendChild(barra);
  }
})();
