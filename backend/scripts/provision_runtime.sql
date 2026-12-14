-- Run after alembic upgrade head on the dedicated database, as migration owner.
-- Create nexus_runtime separately with a strong password; do not store it here.
-- Runtime is deliberately not table owner, superuser or BYPASSRLS.
DO $$
DECLARE t text;
BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='nexus_runtime' AND rolcanlogin AND NOT rolsuper AND NOT rolbypassrls AND NOT rolcreaterole AND NOT rolcreatedb) THEN
   RAISE EXCEPTION 'Create a restricted nexus_runtime login first';
 END IF;
 FOREACH t IN ARRAY ARRAY['nexus_workspaces','nexus_memberships','nexus_agents','nexus_agent_versions','nexus_provider_connections','nexus_executions','nexus_service_policies','nexus_policy_audit','nexus_admin_grants','nexus_admin_grant_audit','nexus_global_policy','nexus_suspended_users','nexus_governance_audit','nexus_platform_keys','nexus_provider_tests'] LOOP
   EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON public.%I TO nexus_runtime',t);
   EXECUTE format('DROP POLICY IF EXISTS nexus_backend ON public.%I',t);
   EXECUTE format('CREATE POLICY nexus_backend ON public.%I TO nexus_runtime USING (true) WITH CHECK (true)',t);
 END LOOP;
END $$;
GRANT USAGE ON SCHEMA public TO nexus_runtime;
REVOKE UPDATE, DELETE ON public.nexus_policy_audit, public.nexus_admin_grant_audit, public.nexus_governance_audit FROM nexus_runtime;
-- Backend membership checks remain the tenant boundary. This role must never be exposed to browser clients.
