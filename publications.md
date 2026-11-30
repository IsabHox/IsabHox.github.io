---
layout: page
title: Publications
subtitle: Papers from the team
---

{% comment %}
  Ne pas modifier cette page. Les publications viennent de formated_bib.bib dans Overleaf
  (_data/publications.yml est généré automatiquement). Liens de code et de données en plus :
  _data/publication-extras.yml.
{% endcomment %}

{% assign sections = "journal:Journal articles|preprint:Preprints|inprep:In preparation|conference:Conference papers|abstract:Conference abstracts" | split: "|" %}
{% for s in sections %}
{% assign key = s | split: ":" | first %}
{% assign label = s | split: ":" | last %}
{% assign pubs = site.data.publications | where: "type", key | sort: "year" | reverse %}
{% if pubs.size > 0 %}
## {{ label }}
{% for p in pubs %}
<div class="pub">
  <span class="pub-authors">{{ p.authors | replace: "Hoxha, I.", "<strong>Hoxha, I.</strong>" }}</span> ({{ p.year }}).
  <span class="pub-title">{{ p.title }}</span>.
  {% if p.venue %}<em>{{ p.venue }}</em>.{% endif %}
  <span class="pub-links">
  {% if p.doi %}<a href="https://doi.org/{{ p.doi }}">DOI</a>{% endif %}
  {% if p.link %}<a href="{{ p.link }}">Article</a>{% endif %}
  {% if p.pdf %}<a href="{{ p.pdf }}">PDF</a>{% endif %}
  {% if p.code %}<a href="{{ p.code }}">Code</a>{% endif %}
  {% if p.data %}<a href="{{ p.data }}">Data</a>{% endif %}
  </span>
</div>
{% endfor %}
{% endif %}
{% endfor %}
