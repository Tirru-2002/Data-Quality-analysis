"""
Missing Data Analyzer for Data Engineering
Python Version: 3.11
Author: Data Engineering Script
Description: Analyzes missing data across all columns and provides recommendations
"""

import pandas as pd
import numpy as np
from typing import Union, Dict, List, Tuple
import sys


class MissingDataAnalyzer:
    """
    A class to analyze missing data in datasets and provide actionable recommendations.
    """
    
    def __init__(self, dataset: Union[pd.DataFrame, str]):
        """
        Initialize the analyzer with a dataset.
        
        Args:
            dataset: Either a pandas DataFrame or path to a CSV/Excel file
        """
        if isinstance(dataset, str):
            # Load dataset from file
            if dataset.endswith('.csv'):
                self.df = pd.read_csv(dataset)
            elif dataset.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(dataset)
            else:
                raise ValueError("File must be CSV or Excel format")
        elif isinstance(dataset, pd.DataFrame):
            self.df = dataset
        else:
            raise TypeError("Dataset must be a pandas DataFrame or file path")
        
        self.total_rows = len(self.df)
        self.missing_analysis = {}
        
    def _count_missing_values(self, column: pd.Series) -> int:
        """
        Count missing values in a column including None, NaN, empty strings, and whitespace.
        
        Args:
            column: A pandas Series (column)
            
        Returns:
            Count of missing values
        """
        # Count None and NaN
        null_count = column.isna().sum()
        
        # For string columns, also count empty strings and whitespace
        if column.dtype == 'object':
            empty_count = (column.str.strip() == '').sum() if column.notna().any() else 0
            null_count += empty_count
            
        return null_count
    
    def _calculate_missing_percentage(self, missing_count: int) -> float:
        """
        Calculate the percentage of missing values.
        
        Args:
            missing_count: Number of missing values
            
        Returns:
            Percentage of missing values (rounded to 2 decimal places)
        """
        if self.total_rows == 0:
            return 0.0
        return round((missing_count / self.total_rows) * 100, 2)
    
    def _get_recommendation(self, percentage: float) -> Dict[str, str]:
        """
        Get recommendation based on missing data percentage.
        
        Args:
            percentage: Percentage of missing data
            
        Returns:
            Dictionary with category and recommendation
        """
        if percentage < 5:
            return {
                'category': '< 5% missing',
                'severity': 'LOW',
                'recommendation': 'Simple imputation methods (mean/median/mode) are usually sufficient',
                'action': 'SAFE TO IMPUTE'
            }
        elif 5 <= percentage < 15:
            return {
                'category': '5-15% missing',
                'severity': 'MODERATE',
                'recommendation': 'Consider more advanced methods like multiple imputation',
                'action': 'USE ADVANCED IMPUTATION'
            }
        elif 15 <= percentage <= 40:
            return {
                'category': '15-40% missing',
                'severity': 'HIGH',
                'recommendation': 'Use sophisticated methods like model-based imputation with caution',
                'action': 'CAUTION REQUIRED'
            }
        else:  # > 40%
            return {
                'category': '> 40% missing',
                'severity': 'CRITICAL',
                'recommendation': 'Consider whether to keep the variable at all (may introduce too much bias)',
                'action': 'CONSIDER DROPPING'
            }
    
    def analyze(self) -> Dict[str, Dict]:
        """
        Analyze missing data for all columns in the dataset.
        
        Returns:
            Dictionary containing analysis results for each column
        """
        for column_name in self.df.columns:
            column = self.df[column_name]
            
            # Count missing values
            missing_count = self._count_missing_values(column)
            
            # Calculate percentage
            missing_percentage = self._calculate_missing_percentage(missing_count)
            
            # Get recommendation
            recommendation = self._get_recommendation(missing_percentage)
            
            # Store analysis
            self.missing_analysis[column_name] = {
                'total_values': self.total_rows,
                'missing_count': missing_count,
                'valid_count': self.total_rows - missing_count,
                'missing_percentage': missing_percentage,
                'data_type': str(column.dtype),
                **recommendation
            }
        
        return self.missing_analysis
    
    def print_summary(self) -> None:
        """
        Print a formatted summary of the missing data analysis.
        """
        if not self.missing_analysis:
            self.analyze()
        
        print("=" * 100)
        print("MISSING DATA ANALYSIS REPORT".center(100))
        print("=" * 100)
        print(f"\nTotal Rows in Dataset: {self.total_rows:,}")
        print(f"Total Columns: {len(self.df.columns)}")
        print("\n" + "=" * 100)
        
        # Group columns by severity
        severity_groups = {'LOW': [], 'MODERATE': [], 'HIGH': [], 'CRITICAL': []}
        
        for col_name, analysis in self.missing_analysis.items():
            severity_groups[analysis['severity']].append((col_name, analysis))
        
        # Print each severity group
        for severity in ['LOW', 'MODERATE', 'HIGH', 'CRITICAL']:
            if severity_groups[severity]:
                print(f"\n{'=' * 100}")
                print(f"SEVERITY: {severity}".center(100))
                print(f"{'=' * 100}\n")
                
                for col_name, analysis in severity_groups[severity]:
                    self._print_column_analysis(col_name, analysis)
    
    def _print_column_analysis(self, column_name: str, analysis: Dict) -> None:
        """
        Print detailed analysis for a single column.
        
        Args:
            column_name: Name of the column
            analysis: Analysis dictionary for the column
        """
        print(f"Column: {column_name}")
        print(f"  Data Type: {analysis['data_type']}")
        print(f"  Missing Values: {analysis['missing_count']:,} out of {analysis['total_values']:,}")
        print(f"  Missing Percentage: {analysis['missing_percentage']}%")
        print(f"  Category: {analysis['category']}")
        print(f"  Recommendation: {analysis['recommendation']}")
        print(f"  Suggested Action: {analysis['action']}")
        print("-" * 100)
    
    def get_summary_dataframe(self) -> pd.DataFrame:
        """
        Get the analysis results as a pandas DataFrame.
        
        Returns:
            DataFrame with analysis results sorted by missing percentage (descending)
        """
        if not self.missing_analysis:
            self.analyze()
        
        df_summary = pd.DataFrame.from_dict(self.missing_analysis, orient='index')
        df_summary.index.name = 'column_name'
        df_summary = df_summary.reset_index()
        
        # Sort by missing percentage (descending)
        df_summary = df_summary.sort_values('missing_percentage', ascending=False)
        
        return df_summary
    
    def export_report(self, output_path: str = 'missing_data_report.csv') -> None:
        """
        Export the analysis report to a CSV file.
        
        Args:
            output_path: Path to save the CSV file
        """
        summary_df = self.get_summary_dataframe()
        summary_df.to_csv(output_path, index=False)
        print(f"\nReport exported successfully to: {output_path}")


def main():
    """
    Main function to demonstrate usage of the MissingDataAnalyzer.
    """
    # Example 1: Create a sample dataset with missing values
    print("Creating sample dataset for demonstration...\n")
    
    np.random.seed(42)
    sample_size = 1000
    
    sample_data = {
        'customer_id': range(1, sample_size + 1),
        'age': [np.random.randint(18, 80) if np.random.random() > 0.02 else None 
                for _ in range(sample_size)],  # 2% missing
        'income': [np.random.randint(20000, 150000) if np.random.random() > 0.08 else None 
                   for _ in range(sample_size)],  # 8% missing
        'credit_score': [np.random.randint(300, 850) if np.random.random() > 0.18 else None 
                        for _ in range(sample_size)],  # 18% missing
        'phone_number': [f"555-{np.random.randint(1000, 9999)}" if np.random.random() > 0.45 else '' 
                        for _ in range(sample_size)],  # 45% missing (empty strings)
        'email': [f"user{i}@example.com" for i in range(sample_size)],  # 0% missing
    }
    
    df_sample = pd.DataFrame(sample_data)
    
    # Example 2: Analyze the dataset
    analyzer = MissingDataAnalyzer(df_sample)
    
    # Perform analysis
    results = analyzer.analyze()
    
    # Print formatted summary
    analyzer.print_summary()
    
    # Export report
    analyzer.export_report('missing_data_report.csv')
    
    # Get summary as DataFrame
    summary_df = analyzer.get_summary_dataframe()
    print("\n" + "=" * 100)
    print("SUMMARY TABLE (sorted by missing percentage)")
    print("=" * 100)
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
