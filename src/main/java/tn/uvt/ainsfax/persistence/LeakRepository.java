package tn.uvt.ainsfax.persistence;

import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityManagerFactory;
import jakarta.persistence.EntityTransaction;
import tn.uvt.ainsfax.domain.LeakStatus;

import java.util.List;
import java.util.Optional;
import java.util.function.Function;

public class LeakRepository {
    private final EntityManagerFactory emf = Jpa.factory();

    public List<LeakReportEntity> findAll(LeakStatus status, String zoneCode) {
        return read(em -> {
            StringBuilder jpql = new StringBuilder("select l from LeakReportEntity l where 1=1");
            if (status != null) jpql.append(" and l.statut = :status");
            if (zoneCode != null && !zoneCode.isBlank()) jpql.append(" and l.zoneCode = :zone");
            jpql.append(" order by l.scorePriorite desc, l.creeLe desc");
            var query = em.createQuery(jpql.toString(), LeakReportEntity.class);
            if (status != null) query.setParameter("status", status);
            if (zoneCode != null && !zoneCode.isBlank()) query.setParameter("zone", zoneCode.trim());
            return query.getResultList();
        });
    }

    public Optional<LeakReportEntity> findById(long id) {
        return read(em -> Optional.ofNullable(em.find(LeakReportEntity.class, id)));
    }

    public long count() {
        return read(em -> em.createQuery("select count(l) from LeakReportEntity l", Long.class).getSingleResult());
    }

    public LeakReportEntity save(LeakReportEntity entity) {
        return write(em -> { em.persist(entity); return entity; });
    }

    public LeakReportEntity update(LeakReportEntity entity) {
        return write(em -> em.merge(entity));
    }

    public boolean delete(long id) {
        return write(em -> {
            LeakReportEntity found = em.find(LeakReportEntity.class, id);
            if (found == null) return false;
            em.remove(found);
            return true;
        });
    }

    private <T> T read(Function<EntityManager, T> action) {
        EntityManager em = emf.createEntityManager();
        try { return action.apply(em); }
        finally { em.close(); }
    }

    private <T> T write(Function<EntityManager, T> action) {
        EntityManager em = emf.createEntityManager();
        EntityTransaction tx = em.getTransaction();
        try {
            tx.begin();
            T result = action.apply(em);
            tx.commit();
            return result;
        } catch (RuntimeException ex) {
            if (tx.isActive()) tx.rollback();
            throw ex;
        } finally { em.close(); }
    }
}
