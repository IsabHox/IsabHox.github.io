---
layout: page
title: Curriculum vitae
subtitle: Postdoctoral researcher in computational neuroscience
---

{% comment %}
  Ne pas modifier cette page. Le CV vient d'Overleaf (_data/cv.yml est généré
  automatiquement), les publications viennent de _data/publications.yml.
{% endcomment %}

{% assign cv = site.data.cv %}
<nav class="cv-toc" aria-label="CV sections">
  {% for s in cv.sections %}<a href="#{{ s.id }}">{{ s.title }}</a>{% endfor %}
  <a class="cv-pdf-link" href="{{ site.cv-pdf | relative_url }}" download>PDF version</a>
</nav>

<div class="cv">
{% for s in cv.sections %}
  <section class="cv-section" id="{{ s.id }}">
    <h2>{{ s.title }}</h2>
    {% if s.text %}<p class="cv-text">{{ s.text }}</p>{% endif %}
    {% if s.publications %}
      {% assign groups = "journal:Journal articles|conference:Conference papers|preprint:Preprints|inprep:In preparation" | split: "|" %}
      {% for g in groups %}
        {% assign key = g | split: ":" | first %}
        {% assign pubs = site.data.publications | where: "type", key | sort: "year" | reverse %}
        {% if pubs.size > 0 %}
        <h3 class="cv-sub">{{ g | split: ":" | last }}</h3>
        {% for p in pubs %}
        <div class="cv-entry">
          <div class="cv-when">{{ p.year }}</div>
          <div class="cv-what">
            <div class="cv-desc cv-pub">{{ p.authors | replace: "Hoxha, I.", "<strong>Hoxha, I.</strong>" }} <span class="cv-title">{{ p.title }}</span>.{% if p.venue %} <em>{{ p.venue }}</em>.{% endif %}
            {% if p.doi %}<a href="https://doi.org/{{ p.doi }}">DOI</a>{% elsif p.link %}<a href="{{ p.link }}">Link</a>{% elsif p.pdf %}<a href="{{ p.pdf }}">PDF</a>{% endif %}</div>
          </div>
        </div>
        {% endfor %}
        {% endif %}
      {% endfor %}
      <p class="cv-more"><a href="{{ '/publications' | relative_url }}">All publications, abstracts and code</a></p>
    {% elsif s.groups %}
      {% for g in s.groups %}
      <h3 class="cv-sub">{{ g.subtitle }}</h3>
      {% for e in g.entries %}{% include cv-entry.html e=e %}{% endfor %}
      {% endfor %}
    {% else %}
      {% for e in s.entries %}{% include cv-entry.html e=e %}{% endfor %}
    {% endif %}
  </section>
{% endfor %}
</div>
