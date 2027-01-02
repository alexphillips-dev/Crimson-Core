# Reject unknown installers before changing the live runtime.
inspect_queue
if [[ "$queue" != none ]]; then
    mkdir -p -- "$config"
    claim_queue
fi
finish_queue
stage_login_hook
stage_runtime
retire_owned_login
commit_transaction
prune_archives ""
echo "$identity removed. Refresh open tabs. Preferences retained on flash."
