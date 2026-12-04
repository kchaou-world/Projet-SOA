package tn.uvt.ainsfax.soap;

import jakarta.xml.bind.annotation.XmlAccessType;
import jakarta.xml.bind.annotation.XmlAccessorType;
import jakarta.xml.bind.annotation.XmlType;

@XmlAccessorType(XmlAccessType.FIELD)
@XmlType(name = "InvalidAssessmentFault", namespace = PrioritySoapPort.NS)
public class PriorityFaultInfo {
    private String code;
    private String message;
    public PriorityFaultInfo() { }
    public PriorityFaultInfo(String code, String message) { this.code = code; this.message = message; }
    public String getCode() { return code; }
    public void setCode(String code) { this.code = code; }
    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
}
