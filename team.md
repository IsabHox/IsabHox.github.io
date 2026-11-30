---
layout: page
title: Team
subtitle: The people behind the research
---

{% comment %}
  Ne pas modifier cette page : les membres se trouvent dans _data/team.yml.
{% endcomment %}

<div class="team">
{% for m in site.data.team %}
  <div class="member">
    {% if m.photo %}<img src="{{ m.photo | relative_url }}" alt="{{ m.name }}">{% endif %}
    <div>
      <h3>{{ m.name }}</h3>
      <p class="member-role">{{ m.role }}</p>
      {% if m.topics %}<p>{{ m.topics }}</p>{% endif %}
      <p class="member-links">
        {% if m.email %}<a href="mailto:{{ m.email }}">Email</a>{% endif %}
        {% if m.website %}<a href="{{ m.website }}">Website</a>{% endif %}
        {% if m.github %}<a href="https://github.com/{{ m.github }}">GitHub</a>{% endif %}
        {% if m.scholar %}<a href="{{ m.scholar }}">Google Scholar</a>{% endif %}
      </p>
    </div>
  </div>
{% endfor %}
</div>
