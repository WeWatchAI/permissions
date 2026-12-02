"""Fail if the AWS role definitions in this repo drift apart.

The JSON files in aws/policies/ are the source of truth. The Terraform module
reads them directly; the CloudFormation template has to repeat them, so this
checks it matches. Also checks VERSION, the CloudFormation version tag and the
changelog agree.
"""

import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
AWS = ROOT / "aws"
EXTERNAL_ID_PLACEHOLDER = "<YOUR_EXTERNAL_ID>"


class CfnLoader(yaml.SafeLoader):
    """SafeLoader that keeps CloudFormation short-form tags (!Ref, !Sub, ...)."""


def _cfn_tag(loader, tag_suffix, node):
    if isinstance(node, yaml.ScalarNode):
        value = loader.construct_scalar(node)
    elif isinstance(node, yaml.SequenceNode):
        value = loader.construct_sequence(node)
    else:
        value = loader.construct_mapping(node)
    return {tag_suffix: value}


CfnLoader.add_multi_constructor("!", _cfn_tag)


def load_json(name):
    return json.loads((AWS / "policies" / name).read_text())


def main() -> int:
    errors = []

    trust = load_json("trust-policy.json")
    deny = load_json("deny-policy.json")
    managed = load_json("managed-policies.json")
    version = (AWS / "VERSION").read_text().strip()

    template = yaml.load((AWS / "cloudformation" / "wewatch-role.yaml").read_text(), Loader=CfnLoader)
    resources = template["Resources"]
    role = resources["WeWatchAccessRole"]["Properties"]

    # Trust policy: same document, with !Ref ExternalId in place of the placeholder.
    cfn_trust = json.loads(
        json.dumps(role["AssumeRolePolicyDocument"]).replace(
            json.dumps({"Ref": "ExternalId"}), json.dumps(EXTERNAL_ID_PLACEHOLDER)
        )
    )
    if cfn_trust != trust:
        errors.append("cloudformation trust policy != aws/policies/trust-policy.json")

    if resources["WeWatchDenyDataAndSecrets"]["Properties"]["PolicyDocument"] != deny:
        errors.append("cloudformation deny policy != aws/policies/deny-policy.json")

    if role["RoleName"] != "WeWatchAccessRole":
        errors.append("cloudformation RoleName must be WeWatchAccessRole")

    managed_names = {p["name"] for p in managed["managedPolicies"]}
    cfn_managed = {
        (arn["Sub"] if isinstance(arn, dict) else arn).rsplit("/", 1)[-1]
        for arn in role["ManagedPolicyArns"]
    }
    if cfn_managed != managed_names:
        errors.append(f"cloudformation managed policies {cfn_managed} != managed-policies.json {managed_names}")

    deny_name = resources["WeWatchDenyDataAndSecrets"]["Properties"]["PolicyName"]
    if deny_name not in {p["name"] for p in managed["inlinePolicies"]}:
        errors.append(f"cloudformation deny policy name {deny_name!r} not in managed-policies.json")

    if any(s["Effect"] != "Deny" for s in deny["Statement"]):
        errors.append("deny-policy.json contains a non-Deny statement")

    cfn_tags = {t["Key"]: t["Value"] for t in role.get("Tags", [])}
    if cfn_tags.get("wewatch:permissions-version") != version:
        errors.append(f"cloudformation version tag != aws/VERSION ({version})")
    if template["Outputs"]["PermissionsVersion"]["Value"] != version:
        errors.append(f"cloudformation PermissionsVersion output != aws/VERSION ({version})")

    changelog = (ROOT / "CHANGELOG.md").read_text()
    if not re.search(rf"^## \[aws\] {re.escape(version)}\b", changelog, re.M):
        errors.append(f"CHANGELOG.md has no '## [aws] {version}' entry")

    for e in errors:
        print(f"FAIL  {e}")
    if not errors:
        print(f"ok    aws {version}: CloudFormation, policies, version and changelog agree")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
