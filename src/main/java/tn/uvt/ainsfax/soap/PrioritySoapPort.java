package tn.uvt.ainsfax.soap;

import jakarta.jws.WebMethod;
import jakarta.jws.WebParam;
import jakarta.jws.WebService;

@WebService(name = "PrioritySoapPort", targetNamespace = PrioritySoapPort.NS)
public interface PrioritySoapPort {
    String NS = "urn:ainsfax:soap:v1";

    @WebMethod(operationName = "assessLeak")
    PriorityAssessment assessLeak(
            @WebParam(name = "debitLitresHeure") double debitLitresHeure,
            @WebParam(name = "populationImpactee") int populationImpactee,
            @WebParam(name = "equipementSensible") boolean equipementSensible,
            @WebParam(name = "joursEstimes") int joursEstimes
    ) throws InvalidAssessmentException;
}
