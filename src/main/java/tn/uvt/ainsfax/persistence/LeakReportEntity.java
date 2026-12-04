package tn.uvt.ainsfax.persistence;

import jakarta.persistence.*;
import tn.uvt.ainsfax.domain.LeakStatus;
import tn.uvt.ainsfax.domain.LeakType;

import java.time.Instant;

@Entity
@Table(name = "signalement_fuite", indexes = {
        @Index(name = "idx_fuite_statut", columnList = "statut"),
        @Index(name = "idx_fuite_zone", columnList = "zone_code")
})
public class LeakReportEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(name = "zone_code", nullable = false, length = 16)
    private String zoneCode;
    @Column(nullable = false, length = 100)
    private String repere;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 32)
    private LeakType type;
    @Column(name = "debit_litres_heure", nullable = false)
    private double debitLitresHeure;
    @Column(name = "population_impactee", nullable = false)
    private int populationImpactee;
    @Column(name = "equipement_sensible", nullable = false)
    private boolean equipementSensible;
    @Column(name = "jours_estimes", nullable = false)
    private int joursEstimes;
    @Column(nullable = false, length = 1000)
    private String description;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 32)
    private LeakStatus statut;
    @Column(name = "perte_litres_jour", nullable = false)
    private long perteLitresJour;
    @Column(name = "score_priorite", nullable = false)
    private int scorePriorite;
    @Column(name = "niveau_priorite", nullable = false, length = 16)
    private String niveauPriorite;
    @Column(nullable = false, length = 500)
    private String recommandation;
    @Column(name = "cree_le", nullable = false, updatable = false)
    private Instant creeLe;
    @Column(name = "modifie_le", nullable = false)
    private Instant modifieLe;

    @PrePersist void onCreate() { creeLe = Instant.now(); modifieLe = creeLe; }
    @PreUpdate void onUpdate() { modifieLe = Instant.now(); }

    public Long getId() { return id; }
    public String getZoneCode() { return zoneCode; }
    public void setZoneCode(String value) { zoneCode = value; }
    public String getRepere() { return repere; }
    public void setRepere(String value) { repere = value; }
    public LeakType getType() { return type; }
    public void setType(LeakType value) { type = value; }
    public double getDebitLitresHeure() { return debitLitresHeure; }
    public void setDebitLitresHeure(double value) { debitLitresHeure = value; }
    public int getPopulationImpactee() { return populationImpactee; }
    public void setPopulationImpactee(int value) { populationImpactee = value; }
    public boolean isEquipementSensible() { return equipementSensible; }
    public void setEquipementSensible(boolean value) { equipementSensible = value; }
    public int getJoursEstimes() { return joursEstimes; }
    public void setJoursEstimes(int value) { joursEstimes = value; }
    public String getDescription() { return description; }
    public void setDescription(String value) { description = value; }
    public LeakStatus getStatut() { return statut; }
    public void setStatut(LeakStatus value) { statut = value; }
    public long getPerteLitresJour() { return perteLitresJour; }
    public void setPerteLitresJour(long value) { perteLitresJour = value; }
    public int getScorePriorite() { return scorePriorite; }
    public void setScorePriorite(int value) { scorePriorite = value; }
    public String getNiveauPriorite() { return niveauPriorite; }
    public void setNiveauPriorite(String value) { niveauPriorite = value; }
    public String getRecommandation() { return recommandation; }
    public void setRecommandation(String value) { recommandation = value; }
    public Instant getCreeLe() { return creeLe; }
    public Instant getModifieLe() { return modifieLe; }
}
