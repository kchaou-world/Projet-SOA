package tn.uvt.ainsfax.soap;

import jakarta.xml.bind.annotation.XmlAccessType;
import jakarta.xml.bind.annotation.XmlAccessorType;
import jakarta.xml.bind.annotation.XmlType;

@XmlAccessorType(XmlAccessType.FIELD)
@XmlType(name = "PriorityAssessment", namespace = PrioritySoapPort.NS)
public class PriorityAssessment {
    private int score;
    private String niveau;
    private long perteLitresJour;
    private String recommandation;
    public PriorityAssessment() { }
    public PriorityAssessment(int score, String niveau, long perteLitresJour, String recommandation) {
        this.score = score; this.niveau = niveau; this.perteLitresJour = perteLitresJour; this.recommandation = recommandation;
    }
    public int getScore() { return score; }
    public void setScore(int score) { this.score = score; }
    public String getNiveau() { return niveau; }
    public void setNiveau(String niveau) { this.niveau = niveau; }
    public long getPerteLitresJour() { return perteLitresJour; }
    public void setPerteLitresJour(long value) { perteLitresJour = value; }
    public String getRecommandation() { return recommandation; }
    public void setRecommandation(String recommandation) { this.recommandation = recommandation; }
}
