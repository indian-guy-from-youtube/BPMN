package kz.kaznu.diplom.processplatform.security;

import org.junit.jupiter.api.Test;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;

import java.time.Instant;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class TenantIdResolverTest {

    private final TenantIdResolver resolver = new TenantIdResolver();

    @Test
    void readsTenantAndSubjectFromVerifiedJwtAuthentication() {
        Jwt jwt = new Jwt(
                "token",
                Instant.now(),
                Instant.now().plusSeconds(60),
                Map.of("alg", "none"),
                Map.of("sub", "user-1", "tenant_id", "tenant-1"));

        JwtAuthenticationToken authentication = new JwtAuthenticationToken(jwt);

        assertEquals("tenant-1", resolver.requireTenantId(authentication));
        assertEquals("user-1", resolver.requireSubject(authentication));
    }

    @Test
    void rejectsTokenWithoutTenantClaim() {
        Jwt jwt = new Jwt(
                "token",
                Instant.now(),
                Instant.now().plusSeconds(60),
                Map.of("alg", "none"),
                Map.of("sub", "user-1"));

        assertThrows(
                InvalidTenantClaimException.class,
                () -> resolver.requireTenantId(new JwtAuthenticationToken(jwt)));
    }
}
