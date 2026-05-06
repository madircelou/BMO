/* ============================================================
   BMO — Gestion des Besoins en Main d'Œuvre
   Main JavaScript v1.0
   ============================================================ */

(function () {
  'use strict';

  /* ---- Sidebar toggle (mobile) ---- */
  const sidebarToggleBtn = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');

  function openSidebar() {
    sidebar && sidebar.classList.add('show');
    overlay && overlay.classList.add('show');
    document.body.style.overflow = 'hidden';
  }

  function closeSidebar() {
    sidebar && sidebar.classList.remove('show');
    overlay && overlay.classList.remove('show');
    document.body.style.overflow = '';
  }

  sidebarToggleBtn && sidebarToggleBtn.addEventListener('click', openSidebar);
  overlay && overlay.addEventListener('click', closeSidebar);

  /* ---- Highlight active nav link ---- */
  document.querySelectorAll('#sidebar .nav-link').forEach(link => {
    if (link.getAttribute('href') === window.location.pathname) {
      link.classList.add('active');
    }
  });

  /* ---- Auto-dismiss alerts after 5s ---- */
  document.querySelectorAll('.alert.alert-dismissible').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert && bsAlert.close();
    }, 5000);
  });

  /* ---- Demande form: dynamic contract sections ---- */
  const contratRadios = document.querySelectorAll('input[name="type_contrat"]');
  const cddSection = document.getElementById('section-cdd');
  const cdiSection = document.getElementById('section-cdi');
  const interimSection = document.getElementById('section-interim');
  const dateFin = document.getElementById('id_date_fin');

  function updateContratSections() {
    const selected = document.querySelector('input[name="type_contrat"]:checked');
    if (!selected) return;
    const val = selected.value;

    if (cddSection) cddSection.style.display = val === 'CDD' ? 'block' : 'none';
    if (cdiSection) cdiSection.style.display = val === 'CDI' ? 'block' : 'none';
    if (interimSection) interimSection.style.display = val === 'INTERIM' ? 'block' : 'none';

    // date_fin required only for CDD
    if (dateFin) {
      dateFin.required = val === 'CDD';
      dateFin.closest('.col-md-6') && (dateFin.closest('.col-md-6').querySelector('.required-star') || null)?.classList.toggle('d-none', val !== 'CDD');
    }
  }

  contratRadios.forEach(r => r.addEventListener('change', updateContratSections));
  updateContratSections();

  /* ---- Manutention toggle ---- */
  const manutentionCheck = document.getElementById('id_manutention');
  const manutentionDetails = document.getElementById('manutention-details');

  function toggleManutention() {
    if (manutentionDetails) {
      manutentionDetails.style.display = manutentionCheck && manutentionCheck.checked ? 'block' : 'none';
    }
  }

  manutentionCheck && manutentionCheck.addEventListener('change', toggleManutention);
  toggleManutention();

  /* ---- Confirm delete ---- */
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm || 'Confirmer cette action ?')) {
        e.preventDefault();
      }
    });
  });

  /* ---- Tooltips ---- */
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el, { trigger: 'hover' });
  });

  /* ---- Filter form auto-submit on select change ---- */
  document.querySelectorAll('.filter-auto-submit select').forEach(sel => {
    sel.addEventListener('change', function () {
      this.closest('form').submit();
    });
  });

  /* ---- Demande list: row click ---- */
  document.querySelectorAll('tr[data-href]').forEach(row => {
    row.style.cursor = 'pointer';
    row.addEventListener('click', function (e) {
      if (!e.target.closest('a, button, .btn, form')) {
        window.location.href = this.dataset.href;
      }
    });
  });

  /* ---- Scraping UI ---- */
  const scrapeBtn = document.getElementById('btn-scrape');
  const scrapeResults = document.getElementById('scrape-results');
  const scrapeSpinner = document.getElementById('scrape-spinner');

  if (scrapeBtn) {
    scrapeBtn.addEventListener('click', function () {
      const metier = document.getElementById('id_metier')?.value || '';
      const localisation = document.getElementById('id_localisation')?.value || '';

      scrapeSpinner && (scrapeSpinner.style.display = 'inline-block');
      scrapeBtn.disabled = true;

      fetch(`/scraping/api/?metier=${encodeURIComponent(metier)}&localisation=${encodeURIComponent(localisation)}`)
        .then(r => r.json())
        .then(data => {
          if (scrapeResults) scrapeResults.innerHTML = renderScrapeResults(data);
          scrapeSpinner && (scrapeSpinner.style.display = 'none');
          scrapeBtn.disabled = false;
        })
        .catch(() => {
          scrapeSpinner && (scrapeSpinner.style.display = 'none');
          scrapeBtn.disabled = false;
          if (scrapeResults) scrapeResults.innerHTML = '<div class="alert alert-danger">Erreur lors du scraping.</div>';
        });
    });
  }

  function renderScrapeResults(data) {
    if (!data || data.error) return `<div class="alert alert-warning">${data?.error || 'Aucun résultat.'}</div>`;
    return `
      <div class="row g-3">
        <div class="col-md-3"><div class="stat-card text-center"><div class="stat-value text-primary">${data.salaire_min || '—'}</div><div class="stat-label">Salaire min (€/mois)</div></div></div>
        <div class="col-md-3"><div class="stat-card text-center"><div class="stat-value text-success">${data.salaire_moy || '—'}</div><div class="stat-label">Salaire moyen</div></div></div>
        <div class="col-md-3"><div class="stat-card text-center"><div class="stat-value text-warning">${data.salaire_max || '—'}</div><div class="stat-label">Salaire max</div></div></div>
        <div class="col-md-3"><div class="stat-card text-center"><div class="stat-value text-info">${data.nb_annonces || 0}</div><div class="stat-label">Annonces trouvées</div></div></div>
      </div>`;
  }

  /* ---- France Travail search ---- */
  const ftBtn = document.getElementById('btn-ft-search');
  if (ftBtn) {
    ftBtn.addEventListener('click', function () {
      document.getElementById('ft-form')?.submit();
    });
  }

})();
