package tn.uvt.ainsfax.api;

import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import java.util.Map;

@Path("health")
@Produces(MediaType.APPLICATION_JSON)
public class HealthResource {
    @GET public Map<String, String> get() { return Map.of("service", "AïnSfax", "status", "UP", "version", "1.0.0"); }
}
