import asyncio
import subprocess
import json
import os
import time
from typing import Dict, Optional
from datetime import datetime
import psutil
import requests

class DigitalOceanManager:
    """Manage and monitor DigitalOcean VPS performance"""
    
    def __init__(self):
        self.do_api_key = os.getenv('DIGITALOCEAN_API_KEY')
        self.droplet_id = self._get_droplet_id()
        self.metrics = {
            'cpu_usage': [],
            'memory_usage': [],
            'network_traffic': [],
            'uptime': 0
        }
    
    def _get_droplet_id(self) -> Optional[str]:
        """Get droplet ID from metadata service"""
        try:
            response = requests.get(
                'http://169.254.169.254/metadata/v1/id',
                timeout=2
            )
            return response.text if response.status_code == 200 else None
        except:
            return None
    
    async def get_server_metrics(self) -> Dict:
        """Get current server metrics"""
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        
        # Disk usage
        disk = psutil.disk_usage('/')
        
        # Network
        net_io = psutil.net_io_counters()
        
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'cpu_usage': cpu_percent,
            'memory_usage': memory.percent,
            'memory_available_mb': memory.available / (1024 * 1024),
            'disk_usage': disk.percent,
            'disk_free_gb': disk.free / (1024 * 1024 * 1024),
            'network_sent_mb': net_io.bytes_sent / (1024 * 1024),
            'network_recv_mb': net_io.bytes_recv / (1024 * 1024),
            'uptime_seconds': time.time() - psutil.boot_time()
        }
        
        # Store metrics
        self.metrics['cpu_usage'].append(metrics['cpu_usage'])
        self.metrics['memory_usage'].append(metrics['memory_usage'])
        self.metrics['network_traffic'].append({
            'sent': net_io.bytes_sent,
            'recv': net_io.bytes_recv
        })
        
        # Keep only recent metrics (last 100)
        for key in ['cpu_usage', 'memory_usage']:
            if len(self.metrics[key]) > 100:
                self.metrics[key] = self.metrics[key][-100:]
        
        return metrics
    
    async def optimize_do_performance(self):
        """Optimize DigitalOcean performance settings"""
        # Adjust TCP settings for better performance
        subprocess.run([
            'sysctl', '-w', 'net.core.rmem_max=134217728',
            'sysctl', '-w', 'net.core.wmem_max=134217728',
            'sysctl', '-w', 'net.ipv4.tcp_rmem=4096 87380 134217728',
            'sysctl', '-w', 'net.ipv4.tcp_wmem=4096 65536 134217728'
        ], capture_output=True)
        
        # Increase file descriptor limits
        subprocess.run([
            'sysctl', '-w', 'fs.file-max=2097152'
        ], capture_output=True)
    
    async def auto_scale_if_needed(self):
        """Check if VPS needs scaling (for future implementation)"""
        metrics = await self.get_server_metrics()
        
        # Alert if resource usage is too high
        if metrics['cpu_usage'] > 80:
            print(f"⚠️ High CPU usage: {metrics['cpu_usage']}%")
        
        if metrics['memory_usage'] > 85:
            print(f"⚠️ High memory usage: {metrics['memory_usage']}%")
        
        # Generate recommendation
        recommendation = None
        if metrics['cpu_usage'] > 70 and metrics['memory_usage'] > 70:
            recommendation = "Consider upgrading to a larger Droplet (2 vCPUs, 4GB RAM)"
        
        return recommendation
