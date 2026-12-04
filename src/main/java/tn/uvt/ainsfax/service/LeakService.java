package tn.uvt.ainsfax.service;

import tn.uvt.ainsfax.domain.*;
import tn.uvt.ainsfax.persistence.LeakReportEntity;
import tn.uvt.ainsfax.persistence.LeakRepository;
import tn.uvt.ainsfax.soap.InvalidAssessmentException;
import tn.uvt.ainsfax.soap.PriorityAssessment;
import tn.uvt.ainsfax.soap.PrioritySoapClient;

import jakarta.xml.ws.WebServiceException;
import java.util.List;

public class LeakService {
    private final LeakRepository repository = new LeakRepository();

    public List<LeakReportDto> list(LeakStatus status, String zone) {
        return repository.findAll(status, zone).stream().map(this::toDto).toList();
    }

    public LeakReportDto get(long id) {
        return repository.findById(id).map(this::toDto)
                .orElseThrow(() -> new ApiException(404, "SIGNALEMENT_INTROUVABLE", "Aucun signalement ne porte cet identifiant."));
    }

    public LeakReportDto create(LeakReportRequest request) {
        validate(request);
        PriorityAssessment assessment = assess(request);
        LeakReportEntity entity = new LeakReportEntity();
        apply(entity, request);
        entity.setStatut(LeakStatus.SIGNALEE);
        applyAssessment(entity, assessment);
        return toDto(repository.save(entity));
    }

    public LeakReportDto update(long id, LeakReportRequest request) {
        validate(request);
        LeakReportEntity entity = repository.findById(id)
                .orElseThrow(() -> new ApiException(404, "SIGNALEMENT_INTROUVABLE", "Aucun signalement ne porte cet identifiant."));
        LeakStatus next = request.statut() == null ? entity.getStatut() : request.statut();
        if (!allowed(entity.getStatut(), next)) {
            throw new ApiException(409, "TRANSITION_STATUT_INTERDITE", "Transition de statut interdite : " + entity.getStatut() + " → " + next + ".");
        }
        PriorityAssessment assessment = assess(request);
        apply(entity, request);
        entity.setStatut(next);
        applyAssessment(entity, assessment);
        return toDto(repository.update(entity));
    }

    public void delete(long id) {
        if (!repository.delete(id)) throw new ApiException(404, "SIGNALEMENT_INTROUVABLE", "Aucun signalement ne porte cet identifiant.");
    }

    private PriorityAssessment assess(LeakReportRequest request) {
        try {
            return PrioritySoapClient.connect().assessLeak(request.debitLitresHeure(), request.populationImpactee(),
                    request.equipementSensible(), request.joursEstimes());
        } catch (InvalidAssessmentException ex) {
            throw new ApiException(422, ex.getFaultInfo().getCode(), ex.getFaultInfo().getMessage());
        } catch (WebServiceException | IllegalStateException ex) {
            throw new ApiException(503, "SERVICE_SOAP_INDISPONIBLE", "Le calcul de priorité SOAP ne répond pas. Vérifier le serveur SOAP sur le port 9998.");
        }
    }

    private void validate(LeakReportRequest r) {
        if (r == null) throw new ApiException(400, "CORPS_REQUIS", "Le corps JSON est obligatoire.");
        if (r.zoneCode() == null || !ZoneCatalogService.contains(r.zoneCode()))
            throw new ApiException(422, "ZONE_INCONNUE", "Choisir une zone du catalogue AïnSfax.");
        if (blank(r.repere()) || r.repere().trim().length() > 100)
            throw new ApiException(422, "REPERE_INVALIDE", "Le repère doit contenir entre 1 et 100 caractères.");
        if (r.type() == null) throw new ApiException(422, "TYPE_REQUIS", "Le type de fuite est obligatoire.");
        if (!Double.isFinite(r.debitLitresHeure()) || r.debitLitresHeure() < 0 || r.debitLitresHeure() > 5000)
            throw new ApiException(422, "DEBIT_INVALIDE", "Le débit doit être compris entre 0 et 5000 L/h.");
        if (r.populationImpactee() < 0 || r.populationImpactee() > 100000)
            throw new ApiException(422, "POPULATION_INVALIDE", "La population doit être comprise entre 0 et 100000 personnes.");
        if (r.joursEstimes() < 0 || r.joursEstimes() > 3650)
            throw new ApiException(422, "ANCIENNETE_INVALIDE", "L’ancienneté doit être comprise entre 0 et 3650 jours.");
        if (blank(r.description()) || r.description().trim().length() > 1000)
            throw new ApiException(422, "DESCRIPTION_INVALIDE", "La description doit contenir entre 1 et 1000 caractères.");
    }

    private boolean allowed(LeakStatus from, LeakStatus to) {
        if (from == to) return true;
        return switch (from) {
            case SIGNALEE -> to == LeakStatus.ANALYSEE;
            case ANALYSEE -> to == LeakStatus.SIGNALEE || to == LeakStatus.INTERVENTION_PLANIFIEE;
            case INTERVENTION_PLANIFIEE -> to == LeakStatus.ANALYSEE || to == LeakStatus.RESOLUE;
            case RESOLUE -> to == LeakStatus.ANALYSEE;
        };
    }

    private void apply(LeakReportEntity e, LeakReportRequest r) {
        e.setZoneCode(r.zoneCode().trim().toUpperCase());
        e.setRepere(r.repere().trim()); e.setType(r.type());
        e.setDebitLitresHeure(r.debitLitresHeure()); e.setPopulationImpactee(r.populationImpactee());
        e.setEquipementSensible(r.equipementSensible()); e.setJoursEstimes(r.joursEstimes());
        e.setDescription(r.description().trim());
    }
    private void applyAssessment(LeakReportEntity e, PriorityAssessment a) {
        e.setPerteLitresJour(a.getPerteLitresJour()); e.setScorePriorite(a.getScore());
        e.setNiveauPriorite(a.getNiveau()); e.setRecommandation(a.getRecommandation());
    }
    private LeakReportDto toDto(LeakReportEntity e) {
        String name = ZoneCatalogService.findZones(false).stream().filter(z -> z.code().equals(e.getZoneCode()))
                .map(ZoneDto::nom).findFirst().orElse("Zone inconnue");
        return new LeakReportDto(e.getId(), e.getZoneCode(), name, e.getRepere(), e.getType(),
                e.getDebitLitresHeure(), e.getPerteLitresJour(), e.getPopulationImpactee(),
                e.isEquipementSensible(), e.getJoursEstimes(), e.getScorePriorite(), e.getNiveauPriorite(),
                e.getRecommandation(), e.getDescription(), e.getStatut(), e.getCreeLe().toString(), e.getModifieLe().toString());
    }
    private boolean blank(String value) { return value == null || value.isBlank(); }
}
