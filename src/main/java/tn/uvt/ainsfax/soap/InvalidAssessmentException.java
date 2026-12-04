package tn.uvt.ainsfax.soap;

import jakarta.xml.ws.WebFault;

@WebFault(name = "InvalidAssessmentFault", targetNamespace = PrioritySoapPort.NS)
public class InvalidAssessmentException extends Exception {
    private final PriorityFaultInfo faultInfo;
    public InvalidAssessmentException(String message, PriorityFaultInfo faultInfo) {
        super(message); this.faultInfo = faultInfo;
    }
    public PriorityFaultInfo getFaultInfo() { return faultInfo; }
}
