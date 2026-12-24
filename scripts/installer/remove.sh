# Cancel a pending next-boot update, if present. User settings remain on flash.
pending="$flash/plugins-nextboot"
[[ ! -L "$pending" ]] || fail "Unexpected next-boot symlink."
if [[ -d "$pending" ]]; then
    rm -f -- "$pending/crimson-core.plg"
fi
rm -rf -- "$live"
echo "Crimson Core removed. Refresh open tabs. Preferences retained on flash."
