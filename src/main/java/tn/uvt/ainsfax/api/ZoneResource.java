package tn.uvt.ainsfax.api;

import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import tn.uvt.ainsfax.service.ZoneCatalogService;

@Path("zones")
public class ZoneResource {
    @GET @Produces(MediaType.APPLICATION_JSON)
    public Response zones(@QueryParam("prioritaires") boolean prioritiesOnly) {
        return Response.ok(ZoneCatalogService.findZones(prioritiesOnly)).build();
    }

    @GET @Path("catalogue.xml") @Produces(MediaType.APPLICATION_XML)
    public String xml() { return ZoneCatalogService.xml(); }

    @GET @Path("catalogue.xsd") @Produces("application/xml")
    public String xsd() { return ZoneCatalogService.xsd(); }
}
