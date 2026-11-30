---
layout: page
title: Research vision
subtitle: How agents learn, anticipate and decide in uncertain environments
---

{% comment %}
  Ne pas modifier cette page : le contenu se trouve dans _data/vision.yml.
{% endcomment %}

{% assign v = site.data.vision %}
<div class="vision">
  <div class="vision-hub">
    <img class="vision-brain" src="{{ '/assets/img/brain-bullet.svg' | relative_url }}" alt="">
    <p class="vision-question">{{ v.question }}</p>
    <p class="vision-intro">{{ v.intro }}</p>
  </div>
  <div class="vision-axes">
    {% for a in v.axes %}
    <section class="vision-axis axis-{{ forloop.index }}">
      <h3>{{ a.title }}</h3>
      <p>{{ a.text }}</p>
      {% if a.keywords %}<p class="vision-kw">{% for k in a.keywords %}<span>{{ k }}</span>{% endfor %}</p>{% endif %}
      {% if a.details %}
      <button type="button" class="vision-more" aria-expanded="false" aria-controls="axis-{{ forloop.index }}" data-axis="{{ forloop.index }}">More details</button>
      {% endif %}
    </section>
    {% endfor %}
  </div>
  {% for a in v.axes %}{% if a.details %}
  <div class="vision-detail axis-{{ forloop.index }}" id="axis-{{ forloop.index }}" hidden>
    <h3>{{ a.title }}</h3>
    {{ a.details | markdownify }}
    <button type="button" class="vision-close" data-axis="{{ forloop.index }}">Close</button>
  </div>
  {% endif %}{% endfor %}
</div>

<script>
(function () {
  var cards = document.querySelectorAll('.vision-axis');
  var buttons = document.querySelectorAll('.vision-more');
  function show(n, scroll) {
    document.querySelectorAll('.vision-detail').forEach(function (d) { d.hidden = d.id !== 'axis-' + n; });
    buttons.forEach(function (b) {
      var on = b.dataset.axis === String(n);
      b.setAttribute('aria-expanded', on); b.textContent = on ? 'Hide details' : 'More details';
    });
    cards.forEach(function (c, i) { c.classList.toggle('is-open', String(i + 1) === String(n)); });
    // Sur téléphone, le panneau s'ouvre juste sous l'axe cliqué ; sur ordinateur, sous les trois axes
    if (n) {
      var d = document.getElementById('axis-' + n), card = cards[n - 1];
      if (window.innerWidth <= 760) { card.after(d); } else { document.querySelector('.vision').appendChild(d); }
    }
    if (n && scroll) { document.getElementById('axis-' + n).scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
    if (history.replaceState) { history.replaceState(null, '', n ? '#axis-' + n : location.pathname); }
  }
  cards.forEach(function (c, i) {
    if (!c.querySelector('.vision-more')) return;
    c.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      show(c.classList.contains('is-open') ? null : i + 1, true);
    });
  });
  document.querySelectorAll('.vision-close').forEach(function (b) {
    b.addEventListener('click', function () { show(null, false); });
  });
  var m = location.hash.match(/^#axis-(\d)$/);
  if (m) show(m[1], true);
})();
</script>
