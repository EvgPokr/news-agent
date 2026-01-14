"""Скрипт для экспорта возможностей в CSV."""
import csv
from datetime import datetime
from database import SessionLocal
from models.news import GrantOpportunity


def export_opportunities_to_csv(
    output_file: str = None,
    priority: str = None,
    contacted: bool = None
) -> None:
    """
    Экспортирует возможности в CSV файл.
    
    Args:
        output_file: Путь к выходному файлу
        priority: Фильтр по приоритету (high, medium, low)
        contacted: Фильтр по статусу обработки
    """
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"opportunities_export_{timestamp}.csv"
    
    db = SessionLocal()
    
    try:
        # Формируем запрос
        query = db.query(GrantOpportunity)
        
        if priority:
            query = query.filter(GrantOpportunity.priority_level == priority)
        
        if contacted is not None:
            query = query.filter(GrantOpportunity.contacted == contacted)
        
        opportunities = query.all()
        
        # Записываем в CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Заголовки
            writer.writerow([
                'ID',
                'Organization Name',
                'Organization Type',
                'City',
                'State',
                'Grant Name',
                'Grant Amount',
                'Funding Source',
                'Grant Purpose',
                'Technology Focus',
                'Priority',
                'Score',
                'Website',
                'Email',
                'Phone',
                'Deadline',
                'Article URL',
                'Created At',
                'Contacted',
            ])
            
            # Данные
            for opp in opportunities:
                contact = opp.contact_info or {}
                writer.writerow([
                    opp.id,
                    opp.organization_name,
                    opp.organization_type or '',
                    opp.city or '',
                    opp.state or '',
                    opp.grant_name or '',
                    opp.grant_amount or '',
                    opp.funding_source or '',
                    opp.grant_purpose or '',
                    opp.technology_focus or '',
                    opp.priority_level,
                    f"{opp.relevance_score:.1f}",
                    contact.get('website', ''),
                    contact.get('email', ''),
                    contact.get('phone', ''),
                    opp.deadline.strftime('%Y-%m-%d') if opp.deadline else '',
                    opp.article_url,
                    opp.created_at.strftime('%Y-%m-%d %H:%M'),
                    'Yes' if opp.contacted else 'No',
                ])
        
        print(f"✅ Экспортировано {len(opportunities)} возможностей в {output_file}")
        
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Экспорт возможностей в CSV")
    parser.add_argument(
        "-o", "--output",
        help="Имя выходного файла",
        default=None
    )
    parser.add_argument(
        "-p", "--priority",
        choices=["high", "medium", "low"],
        help="Фильтр по приоритету"
    )
    parser.add_argument(
        "--not-contacted",
        action="store_true",
        help="Только необработанные возможности"
    )
    parser.add_argument(
        "--contacted",
        action="store_true",
        help="Только обработанные возможности"
    )
    
    args = parser.parse_args()
    
    contacted_filter = None
    if args.not_contacted:
        contacted_filter = False
    elif args.contacted:
        contacted_filter = True
    
    export_opportunities_to_csv(
        output_file=args.output,
        priority=args.priority,
        contacted=contacted_filter
    )


