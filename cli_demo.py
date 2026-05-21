"""
CLI Demo Tool for Arrivia Travel Recommendations
Demonstrates the end-to-end recommendation flow
"""
import asyncio
import httpx
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

console = Console()
API_BASE_URL = "http://localhost:8000"


async def demo_member_profile(member_id: str):
    """Demo: Fetch and display member profile"""
    console.print(f"\n[bold cyan]Fetching member profile: {member_id}[/bold cyan]")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_BASE_URL}/member/{member_id}")
            response.raise_for_status()
            member = response.json()
            
            # Display member info
            console.print(Panel(
                f"[bold]Member ID:[/bold] {member['member_id']}\n"
                f"[bold]Loyalty Tier:[/bold] {member['loyalty_tier']}\n"
                f"[bold]Partner:[/bold] {member['partner_id']}\n"
                f"[bold]Travel History:[/bold] {len(member['travel_history'])} bookings",
                title="Member Profile",
                border_style="green"
            ))
            
            # Display travel history
            if member['travel_history']:
                table = Table(title="Travel History")
                table.add_column("Destination", style="cyan")
                table.add_column("Type", style="magenta")
                table.add_column("Date", style="yellow")
                
                for booking in member['travel_history']:
                    table.add_row(
                        booking['destination'],
                        booking['booking_type'],
                        booking['booking_date']
                    )
                
                console.print(table)
            
            return member
        
        except httpx.HTTPStatusError as e:
            console.print(f"[bold red]Error: {e.response.status_code} - {e.response.text}[/bold red]")
            return None


async def demo_partner_config(partner_id: str):
    """Demo: Fetch and display partner configuration"""
    console.print(f"\n[bold cyan]Fetching partner config: {partner_id}[/bold cyan]")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_BASE_URL}/partner/{partner_id}/config")
            response.raise_for_status()
            config = response.json()
            
            # Display partner config
            max_recs = config['max_recommendations'] if config['max_recommendations'] else "Unlimited"
            excluded = ", ".join(config['excluded_categories']) if config['excluded_categories'] else "None"
            
            console.print(Panel(
                f"[bold]Partner:[/bold] {config['partner_name']}\n"
                f"[bold]Max Recommendations:[/bold] {max_recs}\n"
                f"[bold]Excluded Categories:[/bold] {excluded}\n"
                f"[bold]Loyalty Boost:[/bold] {'Enabled' if config['loyalty_boost_enabled'] else 'Disabled'}",
                title="Partner Configuration",
                border_style="blue"
            ))
            
            return config
        
        except httpx.HTTPStatusError as e:
            console.print(f"[bold red]Error: {e.response.status_code} - {e.response.text}[/bold red]")
            return None


async def demo_recommendations(member_id: str, partner_id: str):
    """Demo: Generate and display recommendations"""
    console.print(f"\n[bold cyan]Generating recommendations...[/bold cyan]")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{API_BASE_URL}/recommendations",
                json={"member_id": member_id, "partner_id": partner_id}
            )
            response.raise_for_status()
            result = response.json()
            
            # Display summary
            console.print(Panel(
                f"[bold]Member:[/bold] {result['member_id']} ({result['loyalty_tier']})\n"
                f"[bold]Partner:[/bold] {result['partner_id']}\n"
                f"[bold]Total Available:[/bold] {result['total_available']}\n"
                f"[bold]Total Returned:[/bold] {result['total_returned']}\n"
                f"[bold]Rules Applied:[/bold] {len(result['rules_applied'])}",
                title="Recommendation Summary",
                border_style="yellow"
            ))
            
            # Display rules applied
            if result['rules_applied']:
                console.print("\n[bold]Partner Rules Applied:[/bold]")
                for rule in result['rules_applied']:
                    console.print(f"  • {rule}")
            
            # Display recommendations
            if result['recommendations']:
                table = Table(title="\nPersonalized Travel Recommendations")
                table.add_column("Destination", style="cyan", width=25)
                table.add_column("Category", style="magenta")
                table.add_column("Price Range", style="green")
                table.add_column("Discount", style="yellow")
                table.add_column("Confidence", style="blue")
                
                for rec in result['recommendations']:
                    discount = f"{rec['loyalty_discount']*100:.0f}%" if rec['loyalty_discount'] else "N/A"
                    confidence = f"{rec['confidence_score']*100:.0f}%"
                    
                    table.add_row(
                        rec['destination'],
                        rec['category'],
                        rec['price_range'],
                        discount,
                        confidence
                    )
                
                console.print(table)
            else:
                console.print("[bold red]No recommendations available after applying partner rules[/bold red]")
            
            return result
        
        except httpx.HTTPStatusError as e:
            console.print(f"[bold red]Error: {e.response.status_code} - {e.response.text}[/bold red]")
            return None


async def run_full_demo():
    """Run complete demonstration flow"""
    console.print(Panel.fit(
        "[bold]Arrivia Agentic Travel Recommendations[/bold]\n"
        "End-to-End Demonstration",
        border_style="bold magenta"
    ))
    
    # Test scenarios
    scenarios = [
        {
            "name": "Scenario 1: Platinum Member with Cruise Exclusion",
            "member_id": "member_001",
            "partner_id": "partner_bank_a"
        },
        {
            "name": "Scenario 2: Gold Member with 3-Recommendation Cap",
            "member_id": "member_002",
            "partner_id": "partner_credit_union_b"
        },
    ]
    
    for scenario in scenarios:
        console.print(f"\n\n[bold magenta]{'='*70}[/bold magenta]")
        console.print(f"[bold magenta]{scenario['name']}[/bold magenta]")
        console.print(f"[bold magenta]{'='*70}[/bold magenta]")
        
        # Step 1: Get member profile
        member = await demo_member_profile(scenario['member_id'])
        if not member:
            continue
        
        # Step 2: Get partner config
        config = await demo_partner_config(scenario['partner_id'])
        if not config:
            continue
        
        # Step 3: Generate recommendations
        await demo_recommendations(scenario['member_id'], scenario['partner_id'])
        
        # Wait before next scenario
        await asyncio.sleep(1)
    
    console.print(f"\n\n[bold green]Demo complete![/bold green]")


async def check_api_health():
    """Check if API is running"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_BASE_URL}/health", timeout=2.0)
            response.raise_for_status()
            return True
        except:
            return False


async def main():
    """Main entry point"""
    console.print("[bold]Checking API status...[/bold]")
    
    if not await check_api_health():
        console.print(
            "[bold red]Error: API is not running![/bold red]\n"
            "Please start the API first:\n"
            "  python main.py\n"
        )
        return
    
    console.print("[bold green]API is running![/bold green]\n")
    
    await run_full_demo()


if __name__ == "__main__":
    asyncio.run(main())
