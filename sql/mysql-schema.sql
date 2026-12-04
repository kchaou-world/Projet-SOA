-- AïnSfax — schéma MySQL compatible avec LeakReportEntity
-- Données fictives de démonstration uniquement.
CREATE DATABASE IF NOT EXISTS ainsfax CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ainsfax;

CREATE TABLE IF NOT EXISTS signalement_fuite (
  id BIGINT NOT NULL AUTO_INCREMENT,
  zone_code VARCHAR(16) NOT NULL,
  repere VARCHAR(100) NOT NULL,
  type VARCHAR(32) NOT NULL,
  debit_litres_heure DOUBLE NOT NULL,
  population_impactee INT NOT NULL,
  equipement_sensible BOOLEAN NOT NULL,
  jours_estimes INT NOT NULL,
  description VARCHAR(1000) NOT NULL,
  statut VARCHAR(32) NOT NULL,
  perte_litres_jour BIGINT NOT NULL,
  score_priorite INT NOT NULL,
  niveau_priorite VARCHAR(16) NOT NULL,
  recommandation VARCHAR(500) NOT NULL,
  cree_le TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  modifie_le TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  INDEX idx_fuite_statut (statut),
  INDEX idx_fuite_zone (zone_code),
  CONSTRAINT chk_fuite_debit CHECK (debit_litres_heure >= 0 AND debit_litres_heure <= 5000),
  CONSTRAINT chk_fuite_population CHECK (population_impactee >= 0)
) ENGINE=InnoDB;

INSERT INTO signalement_fuite
(zone_code, repere, type, debit_litres_heure, population_impactee, equipement_sensible, jours_estimes, description, statut, perte_litres_jour, score_priorite, niveau_priorite, recommandation)
SELECT 'SF-01', 'Avenue Habib-Bourguiba', 'CANALISATION', 3500, 15000, FALSE, 15,
       'Jeu pédagogique synthétique : écoulement visible près d’un trottoir.', 'SIGNALEE', 84000, 39, 'MODEREE',
       'Inscrire au prochain passage de l’équipe de secteur.'
WHERE NOT EXISTS (SELECT 1 FROM signalement_fuite);

INSERT INTO signalement_fuite
(zone_code, repere, type, debit_litres_heure, population_impactee, equipement_sensible, jours_estimes, description, statut, perte_litres_jour, score_priorite, niveau_priorite, recommandation)
SELECT 'SF-02', 'Rue des Jasmins', 'COMPTEUR', 3000, 28000, TRUE, 26,
       'Jeu pédagogique synthétique : fuite à proximité d’un équipement sensible.', 'ANALYSEE', 72000, 64, 'HAUTE',
       'Planifier une intervention prioritaire sous 24 heures.'
WHERE NOT EXISTS (SELECT 1 FROM signalement_fuite WHERE zone_code = 'SF-02');

INSERT INTO signalement_fuite
(zone_code, repere, type, debit_litres_heure, population_impactee, equipement_sensible, jours_estimes, description, statut, perte_litres_jour, score_priorite, niveau_priorite, recommandation)
SELECT 'SF-03', 'Route de l’Aéroport', 'BOUCHE_INCENDIE', 3500, 20000, TRUE, 12,
       'Jeu pédagogique synthétique : perte estimée sur une borne incendie.', 'INTERVENTION_PLANIFIEE', 84000, 59, 'HAUTE',
       'Planifier une intervention prioritaire sous 24 heures.'
WHERE NOT EXISTS (SELECT 1 FROM signalement_fuite WHERE zone_code = 'SF-03');
