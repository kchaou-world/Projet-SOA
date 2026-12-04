package tn.uvt.ainsfax.domain;

public record LeakReportDto(
        long id,
        String zoneCode,
        String nomZone,
        String repere,
        LeakType type,
        double debitLitresHeure,
        long perteEstimeeLitresJour,
        int populationImpactee,
        boolean equipementSensible,
        int joursEstimes,
        int scorePriorite,
        String niveauPriorite,
        String recommandation,
        String description,
        LeakStatus statut,
        String creeLe,
        String modifieLe
) { }
