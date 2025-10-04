#offline_sync.py
"""
Offline-first mode with SQLite caching and sync functionality.
Enables entrepreneurs to work without constant internet connectivity.
"""

import sqlite3
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import os


class OfflineCache:
    """Manages local SQLite cache for offline functionality."""
    
    def __init__(self, db_path: str = "data/offline_cache.db"):
        """Initialize offline cache database."""
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Create database tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User profiles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                profile_data TEXT NOT NULL,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                synced INTEGER DEFAULT 0
            )
        """)
        
        # Business plans cache
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS business_plans (
                plan_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                plan_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                synced INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id)
            )
        """)
        
        # Finance options cache
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS finance_options (
                option_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                options_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                synced INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id)
            )
        """)
        
        # Marketing content cache
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS marketing_content (
                content_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                content_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                synced INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES user_profiles(user_id)
            )
        """)
        
        # Sync queue for pending operations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sync_queue (
                queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_type TEXT NOT NULL,
                operation_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                retry_count INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending'
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """
        Save user profile to local cache.
        
        Args:
            user_id: User identifier
            profile_data: Profile information
        
        Returns:
            Success status
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO user_profiles (user_id, profile_data, last_updated, synced)
                VALUES (?, ?, ?, 0)
            """, (user_id, json.dumps(profile_data), datetime.now()))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving profile: {str(e)}")
            return False
    
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve user profile from cache."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT profile_data FROM user_profiles WHERE user_id = ?
            """, (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return json.loads(result[0])
            return None
        except Exception as e:
            print(f"Error retrieving profile: {str(e)}")
            return None
    
    def cache_business_plan(self, user_id: str, plan_id: str, plan_data: Dict[str, Any]) -> bool:
        """Cache business plan locally."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO business_plans (plan_id, user_id, plan_data, created_at, synced)
                VALUES (?, ?, ?, ?, 0)
            """, (plan_id, user_id, json.dumps(plan_data), datetime.now()))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error caching plan: {str(e)}")
            return False
    
    def get_cached_business_plans(self, user_id: str) -> List[Dict[str, Any]]:
        """Retrieve all cached business plans for user."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT plan_id, plan_data, created_at, synced
                FROM business_plans WHERE user_id = ?
                ORDER BY created_at DESC
            """, (user_id,))
            
            results = cursor.fetchall()
            conn.close()
            
            plans = []
            for row in results:
                plan = json.loads(row[1])
                plan['_plan_id'] = row[0]
                plan['_created_at'] = row[2]
                plan['_synced'] = bool(row[3])
                plans.append(plan)
            
            return plans
        except Exception as e:
            print(f"Error retrieving plans: {str(e)}")
            return []
    
    def add_to_sync_queue(self, operation_type: str, operation_data: Dict[str, Any]) -> bool:
        """
        Add operation to sync queue for later execution.
        
        Args:
            operation_type: Type of operation (create, update, delete)
            operation_data: Operation details
        
        Returns:
            Success status
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO sync_queue (operation_type, operation_data, created_at, status)
                VALUES (?, ?, ?, 'pending')
            """, (operation_type, json.dumps(operation_data), datetime.now()))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error adding to sync queue: {str(e)}")
            return False
    
    def get_pending_sync_operations(self) -> List[Dict[str, Any]]:
        """Get all pending sync operations."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT queue_id, operation_type, operation_data, created_at, retry_count
                FROM sync_queue WHERE status = 'pending'
                ORDER BY created_at ASC
            """)
            
            results = cursor.fetchall()
            conn.close()
            
            operations = []
            for row in results:
                operations.append({
                    'queue_id': row[0],
                    'operation_type': row[1],
                    'operation_data': json.loads(row[2]),
                    'created_at': row[3],
                    'retry_count': row[4]
                })
            
            return operations
        except Exception as e:
            print(f"Error getting sync queue: {str(e)}")
            return []
    
    def mark_synced(self, queue_id: int) -> bool:
        """Mark sync operation as completed."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE sync_queue SET status = 'completed'
                WHERE queue_id = ?
            """, (queue_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error marking synced: {str(e)}")
            return False
    
    def increment_retry_count(self, queue_id: int) -> bool:
        """Increment retry count for failed sync operation."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE sync_queue SET retry_count = retry_count + 1
                WHERE queue_id = ?
            """, (queue_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error incrementing retry: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Count records in each table
            cursor.execute("SELECT COUNT(*) FROM user_profiles")
            profiles_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM business_plans")
            plans_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM finance_options")
            finance_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM marketing_content")
            marketing_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM sync_queue WHERE status = 'pending'")
            pending_sync = cursor.fetchone()[0]
            
            # Calculate database size
            cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
            db_size = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'profiles_cached': profiles_count,
                'business_plans_cached': plans_count,
                'finance_options_cached': finance_count,
                'marketing_content_cached': marketing_count,
                'pending_sync_operations': pending_sync,
                'database_size_bytes': db_size,
                'database_size_mb': round(db_size / (1024 * 1024), 2)
            }
        except Exception as e:
            print(f"Error getting stats: {str(e)}")
            return {}


def sync_with_cloud(cache: OfflineCache, simulate: bool = True) -> Dict[str, Any]:
    """
    Sync local cache with cloud/server (stub implementation).
    
    Args:
        cache: OfflineCache instance
        simulate: If True, simulate sync without actual API calls
    
    Returns:
        Sync results
    """
    pending_ops = cache.get_pending_sync_operations()
    
    if simulate:
        # Simulate successful sync
        synced_count = 0
        failed_count = 0
        
        for op in pending_ops:
            # Simulate 90% success rate
            import random
            if random.random() < 0.9:
                cache.mark_synced(op['queue_id'])
                synced_count += 1
            else:
                cache.increment_retry_count(op['queue_id'])
                failed_count += 1
        
        return {
            'sync_attempted': len(pending_ops),
            'synced_successfully': synced_count,
            'sync_failed': failed_count,
            'mode': 'simulated'
        }
    else:
        # TODO: Implement actual API sync
        return {
            'error': 'Cloud sync not yet implemented',
            'pending_operations': len(pending_ops)
        }


if __name__ == "__main__":
    print("Testing Offline Cache & Sync Module...\n")
    
    # Initialize cache
    cache = OfflineCache("data/test_offline_cache.db")
    
    # Test profile caching
    print("=" * 60)
    print("TEST 1: Profile Caching")
    print("=" * 60)
    profile = {
        'name': 'Test User',
        'business_type': 'agriculture',
        'location': 'Rural Maharashtra'
    }
    success = cache.save_user_profile("user001", profile)
    print(f"Profile saved: {success}")
    
    retrieved = cache.get_user_profile("user001")
    print(f"Profile retrieved: {retrieved is not None}")
    
    # Test business plan caching
    print("\n" + "=" * 60)
    print("TEST 2: Business Plan Caching")
    print("=" * 60)
    plan = {
        'business_name': 'Green Farms',
        'business_type': 'agriculture',
        'startup_costs': {'total': 300000}
    }
    success = cache.cache_business_plan("user001", "plan001", plan)
    print(f"Plan cached: {success}")
    
    plans = cache.get_cached_business_plans("user001")
    print(f"Plans retrieved: {len(plans)}")
    
    # Test sync queue
    print("\n" + "=" * 60)
    print("TEST 3: Sync Queue")
    print("=" * 60)
    cache.add_to_sync_queue("create_plan", {'plan_id': 'plan001'})
    cache.add_to_sync_queue("update_profile", {'user_id': 'user001'})
    
    pending = cache.get_pending_sync_operations()
    print(f"Pending sync operations: {len(pending)}")
    
    # Simulate sync
    sync_result = sync_with_cloud(cache, simulate=True)
    print(f"Synced: {sync_result['synced_successfully']}, Failed: {sync_result['sync_failed']}")
    
    # Get stats
    print("\n" + "=" * 60)
    print("TEST 4: Cache Statistics")
    print("=" * 60)
    stats = cache.get_cache_stats()
    print(f"Database size: {stats['database_size_mb']} MB")
    print(f"Cached items: Plans={stats['business_plans_cached']}, Pending sync={stats['pending_sync_operations']}")