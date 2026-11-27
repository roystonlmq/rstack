#!/bin/bash
# Read-only snapshot of what is slowing the Mac. Changes nothing.

echo "== load"; uptime
echo; echo "== memory"; sysctl -n vm.swapusage; memory_pressure 2>/dev/null | tail -1
echo; echo "== top CPU"; ps -Aro pid,%cpu,etime,comm | sed 's|/Applications/||; s|\.app/.*/| >> |' | cut -c1-110 | head -12
echo; echo "== top memory (MB)"; ps -Amo pid,rss,etime,comm | awk 'NR>1{printf "%s %dMB %s %s\n",$1,$2/1024,$3,$4}' | cut -c1-110 | head -10
echo; echo "== process counts"
for p in "claude bg-spare" "claude bg-pty-host" "chrome-devtools-mcp" "Aperitif Renderer" "agent-browser" "Chrome for Testing"; do
  printf "%-22s %s\n" "$p" "$(ps -Ao command | grep -c "$p" | awk '{print $1-1}')"
done
echo; echo "== disk"; df -h / | tail -1
du -sh ~/Library/Caches ~/.Trash ~/Downloads ~/.claude "$TMPDIR" 2>/dev/null
echo; echo "== biggest cache folders"
du -sh ~/Library/Caches/* 2>/dev/null | sort -rh | head -8
echo; echo "== biggest .claude folders"
du -sh ~/.claude/* 2>/dev/null | sort -rh | head -6
