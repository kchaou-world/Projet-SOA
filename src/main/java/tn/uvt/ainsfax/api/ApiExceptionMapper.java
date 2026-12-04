package tn.uvt.ainsfax.api;

import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import tn.uvt.ainsfax.domain.ErrorResponse;
import tn.uvt.ainsfax.service.ApiException;

import java.time.Instant;

@Provider
public class ApiExceptionMapper implements ExceptionMapper<ApiException> {
    @Override public Response toResponse(ApiException ex) {
        return Response.status(ex.getStatus()).entity(new ErrorResponse(ex.getCode(), ex.getMessage(), Instant.now().toString())).build();
    }
}
