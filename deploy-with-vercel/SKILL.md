---
name: deploy-with-vercel
description: Deploy a user-selected website repository to Vercel using available authenticated Vercel tools or CLI. Use only when Vercel deployment is requested; not robotics training or general repository synchronization.
---

# Deploy with Vercel

Use the actual available Vercel connection or CLI and inspect the repository's hosting configuration. Do not assume Cursor Origin, a particular provider, account tier, project, team or tool name. If no usable deployment capability is available, identify what is missing without inventing a deployment or silently switching hosting providers.

Resolve the intended repository, branch/artifact, project and team. Prefer an existing verified project link; honor the user's chosen destination and deployment scope. Inspect uncommitted work and make clear which revision or files will be deployed. Preparation and validation can proceed within the user's request; link projects, publish or change account settings only within the authorized scope. Do not purchase upgrades or change access permissions without a separate explicit request.

Run the site's relevant build checks, deploy with the available documented interface and report the real project, URL and status. Follow the deployment to a terminal state when possible, using bounded status checks. If verification cannot finish, report the last observed state and usable link. Authentication-protected pages are not automatically failed deployments.

Describe the actual error when a tool fails; do not infer product policy from a generic 400/403/404. Never print tokens or secrets. Do not automatically push commits or merge branches solely to trigger deployment.
