package tn.uvt.ainsfax.soap;

import jakarta.xml.ws.Endpoint;

public final class PrioritySoapServer {
    private PrioritySoapServer() { }
    public static void main(String[] args) {
        String address = System.getProperty("ainsfax.soap.address", "http://localhost:9998/soap/priority");
        Endpoint.publish(address, new PrioritySoapService());
        System.out.println("AïnSfax SOAP prêt : " + address + "?wsdl");
    }
}
