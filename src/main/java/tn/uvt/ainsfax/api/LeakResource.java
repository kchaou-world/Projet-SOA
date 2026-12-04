package tn.uvt.ainsfax.api;

import jakarta.ws.rs.*;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import tn.uvt.ainsfax.domain.LeakReportDto;
import tn.uvt.ainsfax.domain.LeakReportRequest;
import tn.uvt.ainsfax.domain.LeakStatus;
import tn.uvt.ainsfax.service.ApiException;
import tn.uvt.ainsfax.service.LeakService;

import java.net.URI;
import java.util.Map;

@Path("leaks")
@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
public class LeakResource {
    private final LeakService service = new LeakService();

    @GET public Response list(@QueryParam("statut") String status, @QueryParam("zone") String zone) {
        LeakStatus parsed = null;
        if (status != null && !status.isBlank()) {
            try { parsed = LeakStatus.valueOf(status.toUpperCase()); }
            catch (IllegalArgumentException ex) { throw new ApiException(400, "FILTRE_STATUT_INVALIDE", "Statut inconnu."); }
        }
        return Response.ok(service.list(parsed, zone)).build();
    }

    @GET @Path("{id}") public LeakReportDto get(@PathParam("id") long id) { return service.get(id); }

    @POST public Response create(LeakReportRequest request, @jakarta.ws.rs.core.Context jakarta.ws.rs.core.UriInfo uri) {
        LeakReportDto created = service.create(request);
        return Response.created(uri.getAbsolutePathBuilder().path(Long.toString(created.id())).build()).entity(created).build();
    }

    @PUT @Path("{id}") public LeakReportDto update(@PathParam("id") long id, LeakReportRequest request) {
        return service.update(id, request);
    }

    @PATCH @Path("{id}/statut") public LeakReportDto updateStatus(@PathParam("id") long id, Map<String, String> body) {
        LeakReportDto current = service.get(id);
        LeakStatus status;
        try { status = LeakStatus.valueOf(body.getOrDefault("statut", "").toUpperCase()); }
        catch (Exception ex) { throw new ApiException(400, "STATUT_INVALIDE", "Fournir un statut connu dans le champ statut."); }
        LeakReportRequest next = new LeakReportRequest(current.zoneCode(), current.repere(), current.type(),
                current.debitLitresHeure(), current.populationImpactee(), current.equipementSensible(),
                current.joursEstimes(), current.description(), status);
        return service.update(id, next);
    }

    @DELETE @Path("{id}") public Response delete(@PathParam("id") long id) {
        service.delete(id); return Response.noContent().build();
    }
}
