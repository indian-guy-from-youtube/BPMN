package kz.kaznu.diplom.processplatform.security;

import org.springframework.security.core.Authentication;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.stereotype.Component;

@Component
public class TenantIdResolver {

    public String requireTenantId(Authentication authentication) {
        if (!(authentication instanceof JwtAuthenticationToken jwtAuthentication)) {
            throw new InvalidTenantClaimException();
        }

        String tenantId = jwtAuthentication.getToken().getClaimAsString("tenant_id");
        if (tenantId == null || tenantId.isBlank()) {
            throw new InvalidTenantClaimException();
        }
        return tenantId;
    }

    public String requireSubject(Authentication authentication) {
        if (!(authentication instanceof JwtAuthenticationToken jwtAuthentication)) {
            throw new InvalidTenantClaimException();
        }

        String subject = jwtAuthentication.getToken().getSubject();
        if (subject == null || subject.isBlank()) {
            throw new InvalidTenantClaimException();
        }
        return subject;
    }
}
