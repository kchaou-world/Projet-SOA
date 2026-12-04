package tn.uvt.ainsfax.domain;

public record LeakReportRequest(
        String zoneCode,
        String repere,
        LeakType type,
        double debitLitresHeure,
        int populationImpactee,
        boolean equipementSensible,
        int joursEstimes,
        String description,
        LeakStatus statut
) { }
