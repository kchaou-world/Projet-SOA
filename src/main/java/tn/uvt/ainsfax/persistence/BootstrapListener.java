package tn.uvt.ainsfax.persistence;

import jakarta.servlet.ServletContextEvent;
import jakarta.servlet.ServletContextListener;
import tn.uvt.ainsfax.domain.LeakStatus;
import tn.uvt.ainsfax.domain.LeakType;
import tn.uvt.ainsfax.service.ZoneCatalogService;

public class BootstrapListener implements ServletContextListener {
    @Override public void contextInitialized(ServletContextEvent event) {
        ZoneCatalogService.validateCatalog();
        LeakRepository repository = new LeakRepository();
        if (repository.count() == 0) seed(repository);
        event.getServletContext().log("AïnSfax initialisé — catalogue XML/XSD validé, base prête.");
    }

    private void seed(LeakRepository repository) {
        create(repository, "SF-01", "Avenue Habib-Bourguiba", LeakType.CANALISATION, 3500, 15000, false, 15,
                "Jeu pédagogique synthétique : écoulement visible près d’un trottoir.", LeakStatus.SIGNALEE, 39, "MODEREE", 84000,
                "Inscrire au prochain passage de l’équipe de secteur.");
        create(repository, "SF-02", "Rue des Jasmins", LeakType.COMPTEUR, 3000, 28000, true, 26,
                "Jeu pédagogique synthétique : fuite à proximité d’un équipement sensible.", LeakStatus.ANALYSEE, 64, "HAUTE", 72000,
                "Planifier une intervention prioritaire sous 24 heures.");
        create(repository, "SF-03", "Route de l’Aéroport", LeakType.BOUCHE_INCENDIE, 3500, 20000, true, 12,
                "Jeu pédagogique synthétique : perte estimée sur une borne incendie.", LeakStatus.INTERVENTION_PLANIFIEE, 59, "HAUTE", 84000,
                "Planifier une intervention prioritaire sous 24 heures.");
    }

    private void create(LeakRepository repository, String zone, String repere, LeakType type, double flow,
                        int population, boolean sensitive, int days, String description, LeakStatus status,
                        int score, String level, long loss, String advice) {
        LeakReportEntity entity = new LeakReportEntity();
        entity.setZoneCode(zone); entity.setRepere(repere); entity.setType(type); entity.setDebitLitresHeure(flow);
        entity.setPopulationImpactee(population); entity.setEquipementSensible(sensitive); entity.setJoursEstimes(days);
        entity.setDescription(description); entity.setStatut(status); entity.setScorePriorite(score);
        entity.setNiveauPriorite(level); entity.setPerteLitresJour(loss); entity.setRecommandation(advice);
        repository.save(entity);
    }

    @Override public void contextDestroyed(ServletContextEvent event) { Jpa.close(); }
}
