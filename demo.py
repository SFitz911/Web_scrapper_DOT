#!/usr/bin/env python3
"""
Demo script to test the python-safer stack
"""

from safer import CompanySnapshot

def main():
    print("=" * 60)
    print("Python-SAFER Stack Demo")
    print("=" * 60)
    print()
    
    # Create client
    print("Creating CompanySnapshot client...")
    client = CompanySnapshot()
    print("✓ Client created successfully")
    print()
    
    # Test 1: Search by name
    print("Test 1: Searching for companies with name 'python'...")
    try:
        results = client.search('python')
        print(f"✓ Search completed! Found {len(results)} results")
        print()
        
        # Display first few results
        print("First 5 search results:")
        for i, company in enumerate(results[:5], 1):
            print(f"  {i}. {company}")
        print()
        
        # Get full company snapshot for first result
        if len(results) > 0:
            print("Getting full company snapshot for first result...")
            company = results[0].get_company_snapshot()
            print(f"✓ Company snapshot retrieved!")
            print(f"  Legal Name: {company.legal_name}")
            print(f"  USDOT: {company.usdot}")
            print(f"  Location: {company.physical_address}")
            print(f"  Drivers: {company.drivers}")
            print(f"  Power Units: {company.power_units}")
            print(f"  Operating Status: {company.operating_authority_status_status}")
            print()
    except Exception as e:
        print(f"✗ Search failed: {e}")
        print()
    
    # Test 2: Get by USDOT number
    print("Test 2: Getting company by USDOT number (698887)...")
    try:
        company = client.get_by_usdot_number(698887)
        print(f"✓ Company retrieved successfully!")
        print(f"  Legal Name: {company.legal_name}")
        print(f"  USDOT: {company.usdot}")
        print(f"  Phone: {company.phone_number}")
        print(f"  Entity Type: {company.entity_type}")
        print()
    except Exception as e:
        print(f"✗ Failed to get company: {e}")
        print()
    
    print("=" * 60)
    print("Demo completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()

