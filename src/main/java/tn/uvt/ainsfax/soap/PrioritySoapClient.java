package tn.uvt.ainsfax.soap;

import jakarta.xml.ws.Service;
import javax.xml.namespace.QName;
import java.net.URL;

public final class PrioritySoapClient {
    private PrioritySoapClient() { }
    public static PrioritySoapPort connect() {
        try {
            String wsdl = System.getProperty("ainsfax.soap.wsdl", "http://localhost:9998/soap/priority?wsdl");
            QName serviceName = new QName(PrioritySoapPort.NS, "AinSfaxPriorityService");
            return Service.create(new URL(wsdl), serviceName).getPort(PrioritySoapPort.class);
        } catch (Exception ex) {
            throw new IllegalStateException("Service SOAP indisponible — démarrer PrioritySoapServer.", ex);
        }
    }
}
