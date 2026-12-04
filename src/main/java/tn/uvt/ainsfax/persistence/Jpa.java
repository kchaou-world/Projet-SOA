package tn.uvt.ainsfax.persistence;

import jakarta.persistence.EntityManagerFactory;
import jakarta.persistence.Persistence;

import java.util.HashMap;
import java.util.Map;

public final class Jpa {
    private static volatile EntityManagerFactory factory;
    private Jpa() { }

    public static EntityManagerFactory factory() {
        if (factory == null) {
            synchronized (Jpa.class) {
                if (factory == null) {
                    Map<String, Object> properties = new HashMap<>();
                    String url = setting("ainsfax.db.url", "AINSFAX_DB_URL",
                            "jdbc:h2:file:./data/ainsfax");
                    String user = setting("ainsfax.db.user", "AINSFAX_DB_USER", "sa");
                    String password = setting("ainsfax.db.password", "AINSFAX_DB_PASSWORD", "");
                    String driver = url.startsWith("jdbc:mysql:") ? "com.mysql.cj.jdbc.Driver" : "org.h2.Driver";
                    properties.put("jakarta.persistence.jdbc.url", url);
                    properties.put("jakarta.persistence.jdbc.user", user);
                    properties.put("jakarta.persistence.jdbc.password", password);
                    properties.put("jakarta.persistence.jdbc.driver", driver);
                    factory = Persistence.createEntityManagerFactory("ainsfaxPU", properties);
                }
            }
        }
        return factory;
    }

    private static String setting(String property, String env, String fallback) {
        String value = System.getProperty(property);
        if (value == null || value.isBlank()) value = System.getenv(env);
        return value == null || value.isBlank() ? fallback : value;
    }

    public static void close() {
        if (factory != null && factory.isOpen()) factory.close();
        factory = null;
    }
}
