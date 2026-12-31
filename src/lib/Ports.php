<?php
declare(strict_types=1);

namespace CrimsonCore;

// A connected UDP socket can also prevent a wildcard bind on its local port.
// Limit work and never turn an incomplete snapshot into an "available" result.
function boundPorts(string $protocol): ?array
{
    $ports = [];
    $remaining = 16384;
    foreach (['', '6'] as $family) {
        $table = '/proc/net/' . $protocol . $family;
        if ($family === '6' && !file_exists($table) && !is_dir('/proc/sys/net/ipv6')) continue;
        $stream = @fopen($table, 'r');
        if (!$stream) return null;
        try {
            if (!str_contains((string)fgets($stream), 'local_address')) return null;
            while (($line = fgets($stream)) !== false) {
                if (--$remaining < 0 || !preg_match('/^\s*\d+:\s+[a-f0-9]+:([a-f0-9]{4})\s+\S+\s+([a-f0-9]{2})\s/i', $line, $match)) {
                    return null;
                }
                $port = hexdec($match[1]);
                if ($port && ($protocol === 'udp' || hexdec($match[2]) === 10)) {
                    $ports[$port] = true;
                }
            }
            if (!feof($stream)) return null;
        } finally {
            fclose($stream);
        }
    }
    return array_keys($ports);
}

function portHints(): void
{
    // Only the authenticated AddContainer head receives these numbers. No
    // addresses, command lines, service names or separately callable endpoint.
    $snapshot = json_encode(['tcp' => boundPorts('tcp'), 'udp' => boundPorts('udp')], JSON_THROW_ON_ERROR);
    echo '<link rel="stylesheet" href="', asset('ports.css'), '">', "\n";
    echo "<script defer data-ports='", $snapshot, "' src=\"", asset('ports.js'), "\"></script>\n";
}

const PORTS_READY = true;
