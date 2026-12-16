# DARS LAB — product scope v1

## Product direction
A multi-tenant, AI-assisted pedagogical workspace for educators and education organizations in Uzbekistan. Teachers remain authors and approvers of lesson content; AI acts as a co-design assistant.

## Accounts and sign-in
- Registration supports email, phone number, or both; at least one verified contact is required for production activation.
- Login supports either email or phone number plus password.
- Each person has an individual account and personal workspace.
- Email and phone verification must be delivered through real providers before production launch.
- A person may belong to one or more education organizations.

## Organization and roles
- Organization membership is separate from the account and carries a role and approval status.
- Self-registration creates a personal teacher workspace by default.
- Creating an organization makes its creator its initial organization administrator.
- Joining an existing organization requires approval.
- Super-administrator is platform-level and cannot be selected during public registration.
- Roles: super_admin, org_admin, methodist, teacher.

## Organization categories
preschool, general_school, specialized_school, vocational, higher_education, supplementary, other.

## Core modules
Dashboard; AI Lesson Studio; Lesson Planner; Curriculum; Assessment Lab; Content Studio; Methodology Lab; Lesson Analytics; Personal Library; Organization Workspace; Administration.

## MVP acceptance criteria
1. Register with email, phone, or both.
2. Log in with email or phone and password.
3. Verify email/phone through configured delivery providers.
4. View personal profile and personal workspace.
5. Create, edit, save and delete lessons.
6. Create resources, assessment samples and reflections.
7. Create organizations and make creator organization administrator.
8. Request membership in an existing organization; request remains pending until approved.
9. Enforce organization-level data isolation and role permissions.
10. Export personal data.

## Not yet implemented
Real SMS/email delivery; password recovery; refresh-token rotation; membership approval/rejection endpoints; super-admin provisioning; granular permissions; production database migration run; AI provider; curriculum retrieval; cloud deployment; backups; monitoring and automated tests.
