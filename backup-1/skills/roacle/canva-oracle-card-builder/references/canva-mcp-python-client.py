#!/usr/bin/env python3
"""
Canva MCP Python Client — Reference Script
============================================
Use this when mcp_canva_* tools are not available in the current Hermes
session (session was started before MCP config was in place).

Usage: python canva-mcp-python-client.py

Requires: pip install mcp (in Hermes venv)

Workflow: generate → create-from-candidate → resize → export → download
"""

import asyncio
import json
import os
import re
import urllib.request
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def generate_oracle_card(
    query: str,
    target_dir: str = "/d/jerrys-brain/canva",
    filename: str = "oracle-card.png",
):
    """
    Full pipeline: generate a Canva design, resize, export, download.

    Args:
        query: The design prompt for generate-design
        target_dir: Where to save the PNG
        filename: Output filename
    """
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # --- Step 1: Generate Design ---
            print("[1/5] Generating design...")
            gen = await session.call_tool("generate-design", {
                "query": query,
                "design_type": "poster",  # "custom" fails!
            })

            raw = gen.content[0].text
            data = json.loads(raw)
            designs = data["job"]["result"]["generated_designs"]
            cand = designs[0]  # Pick first candidate
            design_url = cand["url"]
            candidate_id = cand["candidate_id"]
            print(f"  → Generated: {design_url}")

            # --- Step 2: Create Design From Candidate (gets proper 11-char ID) ---
            print("[2/5] Creating design from candidate...")
            create = await session.call_tool("create-design-from-candidate", {
                "design_id": design_url,
                "candidate_id": candidate_id,
            })
            create_text = create.content[0].text

            # Extract the 11-char design_id from response
            real_id_match = re.search(r'"design_id":\s*"([A-Za-z0-9]{11})"', create_text)
            if not real_id_match:
                print(f"  ✗ Could not extract design_id from: {create_text[:500]}")
                return None
            real_design_id = real_id_match.group(1)
            print(f"  → Design ID: {real_design_id}")

            # --- Step 3: Resize to 1080×1920 ---
            print("[3/5] Resizing to 1080×1920...")
            await session.call_tool("resize-design", {
                "design_id": real_design_id,
                "design_type": {"width": 1080, "height": 1920},  # object!
            })
            print("  ✓ Resized")

            # --- Step 4: Export as PNG ---
            print("[4/5] Exporting PNG...")
            export = await session.call_tool("export-design", {
                "design_id": real_design_id,
                "format": {"type": "png"},  # object, not string!
            })
            export_text = export.content[0].text

            # Find download URL
            dl_match = re.search(r'(https?://[^\s"\'\\,}]+\.(?:png|jpg))', export_text)
            if not dl_match:
                dl_match = re.search(r'"url":\s*"([^"]+)"', export_text)
            if not dl_match:
                print(f"  ✗ No download URL found in: {export_text[:500]}")
                return None

            dl_url = dl_match.group(1) if dl_match.lastindex else dl_match.group(0)
            print(f"  → Download URL: {dl_url[:100]}...")

            # --- Step 5: Download ---
            print("[5/5] Downloading...")
            os.makedirs(target_dir, exist_ok=True)
            out_path = os.path.join(target_dir, filename)

            req = urllib.request.Request(dl_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as resp:
                with open(out_path, "wb") as f:
                    f.write(resp.read())

            size_kb = os.path.getsize(out_path) / 1024
            print(f"  ✓ Saved: {out_path} ({size_kb:.1f} KB)")
            print(f"\n  Edit URL: {design_url}/edit")
            return out_path


async def main():
    # Customize these for your card
    path = await generate_oracle_card(
        query=(
            "Ethereal oracle card titled 'COURAGE' in elegant gold serif "
            "lettering at top center. Deep indigo blue night sky with golden "
            "constellation stars scattered across. A glowing golden crescent "
            "moon in the upper right. Mystical celestial atmosphere, "
            "professional oracle card layout, portrait orientation."
        ),
        target_dir="/d/jerrys-brain/canva",
        filename="courage-card.png",
    )

    if path:
        print(f"\n✅ Card ready: {path}")
    else:
        print("\n❌ Failed to generate card. Check error messages above.")


if __name__ == "__main__":
    asyncio.run(main())
