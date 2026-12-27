"""Run with: python main.py --plots"""
import argparse
import csv
from pathlib import Path
from fuzzy_system import evaluate_applicant, evaluate_house, evaluate_credit

SCENARIOS = [
    ('Low income and assets', 10000, 25000, 100000, 3, 8),
    ('Moderate conditions', 35000, 350000, 250000, 5, 5),
    ('Reference example', 50000, 550000, 400000, 7, 5),
    ('Strong applicant and house', 90000, 900000, 900000, 9, 3),
    ('Strong applicant, weak house', 90000, 900000, 75000, 1, 3),
    ('Low income, high assets', 10000, 800000, 400000, 7, 8),
]


def main():
    parser = argparse.ArgumentParser(description='Hierarchical Mamdani credit assessment')
    parser.add_argument('--income', type=float, default=50000)
    parser.add_argument('--assets', type=float, default=550000)
    parser.add_argument('--market-value', type=float, default=400000)
    parser.add_argument('--location', type=float, default=7)
    parser.add_argument('--interest', type=float, default=5)
    parser.add_argument('--plots', action='store_true', help='Draw and save graphs')
    parser.add_argument('--no-show', action='store_true', help='Save graphs without opening windows')
    parser.add_argument('--scenarios', action='store_true', help='Run six example scenarios')
    args = parser.parse_args()
    output_dir = Path(__file__).resolve().parent / 'outputs'
    output_dir.mkdir(exist_ok=True)
    try:
        applicant, _, _ = evaluate_applicant(args.income, args.assets)
        house, _, _ = evaluate_house(args.market_value, args.location)
        credit, strengths, rules = evaluate_credit(args.income, args.interest, applicant, house)
    except ValueError as error:
        parser.error(str(error))
    print(f'Applicant score: {applicant:.3f} / 10')
    print(f'House score: {house:.3f} / 10')
    print('Active credit rules:')
    for number, strength in rules:
        print(f'  Rule {number}: {strength:.3f}')
    print(f'Credit amount: ${credit:,.2f}')

    if args.scenarios:
        with (output_dir / 'scenarios.csv').open('w', newline='', encoding='utf-8-sig') as stream:
            writer = csv.writer(stream)
            writer.writerow(['Scenario', 'Income', 'Assets', 'Market value', 'Location',
                             'Interest', 'Applicant score', 'House score', 'Credit amount'])
            for name, income, assets, market, location, interest in SCENARIOS:
                applicant_result, _, _ = evaluate_applicant(income, assets)
                house_result, _, _ = evaluate_house(market, location)
                amount, _, _ = evaluate_credit(income, interest, applicant_result, house_result)
                writer.writerow([name, income, assets, market, location, interest,
                                 applicant_result, house_result, amount])
                print(f'{name}: ${amount:,.2f}')
        print(f'Scenario table: {output_dir / "scenarios.csv"}')

    if args.plots:
        if args.no_show:
            import matplotlib
            matplotlib.use('Agg')
        from plots import plot_income, plot_credit
        import matplotlib.pyplot as plt
        plot_income(args.income, output_dir)
        plot_credit(credit, strengths, output_dir)
        print(f'Graphs saved in: {output_dir}')
        if not args.no_show:
            plt.show()
        plt.close('all')


if __name__ == '__main__':
    main()
