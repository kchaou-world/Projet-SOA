package tn.uvt.ainsfax.soap;

import jakarta.jws.WebService;

@WebService(endpointInterface = "tn.uvt.ainsfax.soap.PrioritySoapPort",
        serviceName = "AinSfaxPriorityService", portName = "PrioritySoapPort",
        targetNamespace = PrioritySoapPort.NS)
public class PrioritySoapService implements PrioritySoapPort {
    @Override
    public PriorityAssessment assessLeak(double debitLitresHeure, int populationImpactee,
                                          boolean equipementSensible, int joursEstimes)
            throws InvalidAssessmentException {
        if (!Double.isFinite(debitLitresHeure) || debitLitresHeure < 0 || debitLitresHeure > 5000
                || populationImpactee < 0 || populationImpactee > 100_000
                || joursEstimes < 0 || joursEstimes > 3650) {
            throw new InvalidAssessmentException("Les valeurs dépassent les limites de l’évaluation.",
                    new PriorityFaultInfo("DONNEES_INVALIDES", "Débit 0–5000 L/h, population 0–100000, ancienneté 0–3650 jours."));
        }
        double score = Math.min(40, debitLitresHeure / 5000.0 * 40)
                + Math.min(25, populationImpactee / 100_000.0 * 25)
                + (equipementSensible ? 20 : 0)
                + Math.min(15, joursEstimes / 30.0 * 15);
        int rounded = (int) Math.round(score);
        String level = rounded >= 75 ? "CRITIQUE" : rounded >= 55 ? "HAUTE" : rounded >= 30 ? "MODEREE" : "BASSE";
        String advice = switch (level) {
            case "CRITIQUE" -> "Alerter l’équipe d’astreinte et sécuriser la zone immédiatement.";
            case "HAUTE" -> "Planifier une intervention prioritaire sous 24 heures.";
            case "MODEREE" -> "Inscrire au prochain passage de l’équipe de secteur.";
            default -> "Confirmer le signalement lors de la prochaine tournée.";
        };
        return new PriorityAssessment(rounded, level, Math.round(debitLitresHeure * 24), advice);
    }
}
