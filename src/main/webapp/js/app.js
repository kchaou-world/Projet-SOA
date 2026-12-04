(() => {
  const $ = (selector) => document.querySelector(selector);
  const form = $('#leak-form');
  const formZone = $('#form-zone');
  const filterZone = $('#filter-zone');
  const list = $('#reports-list');
  const toast = $('#toast');
  let zones = [];
  let allReports = [];
  let toastTimer;

  const statusLabels = {
    SIGNALEE: 'Signalée', ANALYSEE: 'Analysée',
    INTERVENTION_PLANIFIEE: 'Intervention planifiée', RESOLUE: 'Résolue'
  };

  async function api(path, options = {}) {
    const response = await fetch(`api/${path}`, {
      ...options,
      headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.headers || {}) }
    });
    if (response.status === 204) return null;
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(payload.message || `Erreur HTTP ${response.status}`);
    return payload;
  }

  function notify(message, error = false) {
    toast.textContent = message;
    toast.classList.toggle('error', error);
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 3600);
  }

  function zoneOptions() {
    const options = zones.map(z => `<option value="${escapeHtml(z.code)}">${escapeHtml(z.nom)} · ${escapeHtml(z.delegation)}</option>`).join('');
    formZone.innerHTML = `<option value="">Choisir une zone</option>${options}`;
    filterZone.innerHTML = `<option value="">Toutes les zones</option>${zones.map(z => `<option value="${escapeHtml(z.code)}">${escapeHtml(z.nom)}</option>`).join('')}`;
  }

  async function load() {
    try {
      const params = new URLSearchParams();
      if ($('#filter-status').value) params.set('statut', $('#filter-status').value);
      if (filterZone.value) params.set('zone', filterZone.value);
      const [reports, all] = await Promise.all([
        api(`leaks${params.size ? `?${params}` : ''}`), api('leaks')
      ]);
      allReports = all;
      renderReports(reports);
      renderMetrics(all);
    } catch (error) {
      list.innerHTML = `<div class="empty-state">Impossible de charger les données. ${escapeHtml(error.message)}</div>`;
      notify(error.message, true);
    }
  }

  function renderMetrics(reports) {
    $('#metric-total').textContent = reports.length;
    $('#metric-loss').textContent = reports.reduce((sum, r) => sum + Number(r.perteEstimeeLitresJour || 0), 0).toLocaleString('fr-FR');
    $('#metric-high').textContent = reports.filter(r => ['HAUTE', 'CRITIQUE'].includes(r.niveauPriorite) && r.statut !== 'RESOLUE').length;
    $('#metric-resolved').textContent = reports.filter(r => r.statut === 'RESOLUE').length;
  }

  function renderReports(reports) {
    if (!reports.length) {
      list.innerHTML = '<div class="empty-state">Aucun signalement ne correspond à ces filtres.</div>';
      return;
    }
    list.innerHTML = reports.map(report => {
      const date = new Date(report.creeLe).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' });
      const next = nextStatuses[report.statut] || [];
      return `<article class="report-card">
        <div class="report-main">
          <div class="report-meta"><span class="priority-dot ${escapeHtml(report.niveauPriorite)}"></span><span>${escapeHtml(report.zoneCode)} · ${escapeHtml(report.nomZone)}</span><span>·</span><span>${date}</span></div>
          <h4 class="report-title">${escapeHtml(report.repere)}</h4>
          <p class="report-description">${escapeHtml(report.description)}</p>
          <div class="report-stats"><span>${Number(report.perteEstimeeLitresJour).toLocaleString('fr-FR')} L / jour estimés</span><span>${Number(report.populationImpactee).toLocaleString('fr-FR')} personnes</span><span>Score ${report.scorePriorite}/100</span></div>
        </div>
        <div class="report-actions"><span class="priority-tag">${escapeHtml(report.niveauPriorite)} · ${escapeHtml(statusLabels[report.statut] || report.statut)}</span><div class="action-links"><button class="mini-action" data-edit="${report.id}" type="button">Modifier</button><button class="mini-action" data-delete="${report.id}" type="button">Supprimer</button>${next.length ? `<select class="mini-action status-select" data-status="${report.id}" aria-label="Changer le statut de ${escapeHtml(report.repere)}"><option value="">Statut…</option>${next.map(s => `<option value="${s}">${statusLabels[s]}</option>`).join('')}</select>` : ''}</div></div>
      </article>`;
    }).join('');
  }

  const nextStatuses = {
    SIGNALEE: ['ANALYSEE'],
    ANALYSEE: ['SIGNALEE', 'INTERVENTION_PLANIFIEE'],
    INTERVENTION_PLANIFIEE: ['ANALYSEE', 'RESOLUE'],
    RESOLUE: ['ANALYSEE']
  };

  function startEdit(id) {
    const report = allReports.find(r => r.id === Number(id));
    if (!report) return;
    form.elements.id.value = report.id;
    form.elements.zoneCode.value = report.zoneCode;
    form.elements.repere.value = report.repere;
    form.elements.type.value = report.type;
    form.elements.debitLitresHeure.value = report.debitLitresHeure;
    form.elements.populationImpactee.value = report.populationImpactee;
    form.elements.joursEstimes.value = report.joursEstimes;
    form.elements.equipementSensible.checked = report.equipementSensible;
    form.elements.description.value = report.description;
    form.elements.statut.value = report.statut;
    $('#status-field').classList.remove('hidden');
    $('#form-title').innerHTML = 'Mettre à jour<br><em>le signalement.</em>';
    $('#submit-button').innerHTML = 'Enregistrer les changements <span aria-hidden="true">↗</span>';
    $('#cancel-edit').classList.remove('hidden');
    $('#signalement').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function resetForm() {
    form.reset();
    form.elements.id.value = '';
    $('#status-field').classList.add('hidden');
    $('#form-title').innerHTML = 'Un écoulement ?<br><em>Faisons-le remonter.</em>';
    $('#submit-button').innerHTML = 'Envoyer le signalement <span aria-hidden="true">↗</span>';
    $('#cancel-edit').classList.add('hidden');
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    const data = new FormData(form);
    const body = {
      zoneCode: data.get('zoneCode'), repere: data.get('repere'), type: data.get('type'),
      debitLitresHeure: Number(data.get('debitLitresHeure')), populationImpactee: Number(data.get('populationImpactee')),
      equipementSensible: data.has('equipementSensible'), joursEstimes: Number(data.get('joursEstimes')),
      description: data.get('description'), ...(data.get('id') ? { statut: data.get('statut') } : {})
    };
    const id = data.get('id');
    try {
      await api(id ? `leaks/${id}` : 'leaks', { method: id ? 'PUT' : 'POST', body: JSON.stringify(body) });
      notify(id ? 'Signalement mis à jour.' : 'Signalement créé. Merci pour votre contribution.');
      resetForm(); await load();
    } catch (error) { notify(error.message, true); }
  });

  list.addEventListener('click', async event => {
    const edit = event.target.closest('[data-edit]');
    const remove = event.target.closest('[data-delete]');
    if (edit) startEdit(edit.dataset.edit);
    if (remove && confirm('Supprimer définitivement ce signalement ?')) {
      try { await api(`leaks/${remove.dataset.delete}`, { method: 'DELETE' }); notify('Signalement supprimé.'); await load(); }
      catch (error) { notify(error.message, true); }
    }
  });

  list.addEventListener('change', async event => {
    const select = event.target.closest('[data-status]');
    if (!select || !select.value) return;
    try {
      await api(`leaks/${select.dataset.status}/statut`, { method: 'PATCH', body: JSON.stringify({ statut: select.value }) });
      notify('Statut actualisé.'); await load();
    } catch (error) { notify(error.message, true); }
  });

  $('#filter-status').addEventListener('change', load);
  filterZone.addEventListener('change', load);
  $('#refresh-button').addEventListener('click', load);
  $('#cancel-edit').addEventListener('click', resetForm);

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
  }

  Promise.all([api('zones'), api('leaks')]).then(([catalogue]) => {
    zones = catalogue;
    zoneOptions();
    return load();
  }).catch(error => {
    list.innerHTML = `<div class="empty-state">Démarrer le service REST pour afficher le tableau. ${escapeHtml(error.message)}</div>`;
    notify('API indisponible. Vérifier le déploiement de ainsfax.war.', true);
  });
})();
