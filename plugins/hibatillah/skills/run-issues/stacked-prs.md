# Registering a stack on GitHub

Read this when a batch is stacked on an earlier batch and the host is GitHub. Other hosts keep plain base-branch chaining.

Each chain is its own stack, and its bottom PR is the chain's first batch. Use plain `gh api` calls against GitHub's [stacked pull requests REST endpoints](https://docs.github.com/en/rest/pulls/stacks). Each PR's base ref must match the previous PR's head ref. PR numbers go in as JSON integers through `--input -`, because `gh api -f pull_requests[]=104` sends strings and the endpoint rejects them.

1. Look up the chain's bottom PR:
   ```sh
   gh api "repos/<owner>/<repo>/stacks?pull_request=<bottom-PR-number>"
   ```
2. **Empty result** (the first time a batch stacks on this chain): create the stack with the chain's PRs opened so far, ordered bottom to top.
   ```sh
   echo '{"pull_requests":[<bottom-PR>,<this-batch-PR>]}' | gh api -X POST repos/<owner>/<repo>/stacks --input -
   ```
3. **Non-empty result**: read its `number`, then add this batch's PR to the top.
   ```sh
   echo '{"pull_requests":[<this-batch-PR>]}' | gh api -X POST repos/<owner>/<repo>/stacks/<stack-number>/add --input -
   ```

Run it once per stacked batch, so a mid-run stop leaves everything opened so far correctly stacked. Done when the lookup returns a stack containing this batch's PR. On an error, report it and carry on.
