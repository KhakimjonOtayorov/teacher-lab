# DARS LAB — product scope v1

## Product direction
A multi-tenant, AI-assisted pedagogical workspace for educators and education organizations in Uzbekistan. Teachers remain the authors and approvers of lesson content; AI acts as a co-design assistant.

## Account and organization model
- Every person has an individual account and personal workspace.
- A person may belong to one or more education organizations.
- Organization membership is separate from the account and carries a role and approval status.
- Self-registration grants a personal teacher workspace by default.
- Creating an organization creates its creator as organization administrator.
- Joining an existing organization requires an approval workflow.
- Super-administrator is a platform-level role, not a role a user can choose during registration.

## Roles
- super_admin: platform-wide administration.
- org_admin: administration limited to their organization.
- methodist: review and methodological feedback within authorized organization scope.
- teacher: own lessons and resources; organization content only where explicitly permitted.

## Organization categories
preschool, general_school, specialized_school, vocational, higher_education, supplementary, other.

## Core modules
Dashboard; AI Lesson Studio; Lesson Planner; Curriculum; Assessment Lab; Content Studio; Methodology Lab; Lesson Analytics; Personal Library; Organization Workspace; Administration.

## MVP acceptance criteria
1. A user can register, log in and view their own profile.
2. A teacher can create a personal lesson and save/edit/delete it.
3. A teacher can create a resource, assessment sample and reflection.
4. A user can create an organization and becomes its initial organization administrator.
5. A user can request membership in an existing organization; request remains pending until approved.
6. Organization data is scoped by organization membership and role.
7. A user can export their personal data.
8. AI endpoints must call a server-side provider integration; API keys must never be exposed in browser code.

## Not yet implemented
Email verification and recovery; membership approval/rejection endpoints; super-admin provisioning; granular permissions; production migrations; audit trail; AI provider; curriculum retrieval; cloud deployment; backups; monitoring and automated tests.
