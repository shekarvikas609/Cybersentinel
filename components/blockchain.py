import pandas as pd
from io import StringIO

def parse_blockchain_csv(csv_text: str) -> pd.DataFrame:
    return pd.read_csv(StringIO(csv_text))

def get_blockchain_summary(df: pd.DataFrame) -> str:
    lines = []
    lines.append(f"Total transactions: {len(df)}")
    lines.append(f"Total ETH moved: {df['value_eth'].sum():.2f} ETH")
    lines.append(f"Failed transactions: {len(df[df['status'] == 'failed'])}")
    lines.append("")

    # Detect high frequency senders (bots/floods)
    sender_counts = df['from_address'].value_counts()
    high_freq = sender_counts[sender_counts > 2]
    if not high_freq.empty:
        lines.append("HIGH FREQUENCY SENDERS (possible bots):")
        for addr, count in high_freq.items():
            total_eth = df[df['from_address'] == addr]['value_eth'].sum()
            lines.append(f"  {addr} — {count} transactions — {total_eth:.2f} ETH total")
        lines.append("")

    # Detect large value transactions
    large_txs = df[df['value_eth'] > 10]
    if not large_txs.empty:
        lines.append("LARGE VALUE TRANSACTIONS (>10 ETH):")
        for _, row in large_txs.iterrows():
            lines.append(f"  {row['from_address']} → {row['to_address']}: {row['value_eth']} ETH at {row['timestamp']}")
        lines.append("")

    # Detect suspicious address patterns
    suspicious_keywords = ['drainer', 'mixer', 'scammer', 'flashbot', 'suspect']
    for keyword in suspicious_keywords:
        matches = df[
            df['from_address'].str.lower().str.contains(keyword) |
            df['to_address'].str.lower().str.contains(keyword)
        ]
        if not matches.empty:
            lines.append(f"SUSPICIOUS PATTERN '{keyword.upper()}' DETECTED:")
            for _, row in matches.iterrows():
                lines.append(f"  {row['from_address']} → {row['to_address']}: {row['value_eth']} ETH")
            lines.append("")

    # Detect failed transaction clusters
    failed = df[df['status'] == 'failed']
    if len(failed) >= 3:
        lines.append(f"FAILED TRANSACTION CLUSTER: {len(failed)} failures detected")
        for _, row in failed.iterrows():
            lines.append(f"  {row['from_address']} → {row['to_address']} FAILED")
        lines.append("")

    return "\n".join(lines)