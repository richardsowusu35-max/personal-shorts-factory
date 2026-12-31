# Publication gates

The evaluation package includes a fail-closed policy function. A publication is denied unless all five independent facts are true: source rights verified, rights cover the exact destination, a human approved the specific clip, the destination account is authorized, and public publishing has been explicitly enabled in runtime policy.

This function is a policy primitive, not yet wired to an engine's publishing API. Do not interpret a passing unit test as proof that an external engine cannot bypass the gate. The future adapter must enforce the decision immediately before any upload and must never expose an alternate ungated route.

Default configuration remains disabled. Credentials, destination account identifiers and private rights evidence stay outside Git.
